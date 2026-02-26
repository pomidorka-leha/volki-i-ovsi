from ursina import *
import random
import math

app = Ursina()

#Настройки окна
window.color = color.hex('#1e1e1e')
window.fps_counter.enabled = False

#Игровые переменные
lives = 300
day = 1
timer = 30
coins = 1200 
fire_rate = 0.6
last_shot = 0
wolf_speed = 1.4
spawn_rate = 2.0
game_active = True
bullet_count = 1
volk = load_texture('volik.png')
ohotnik= load_texture('ohotnik.png')
big_v= load_texture('big volk.png')
trava=load_texture('trava.png')
ambar=load_texture('ambar.png')


ui_parent = Entity(parent=camera.ui)
lives_text = Text(text=f'HP: {lives}', position=(-0.85, 0.45), scale=2, color=color.red, parent=ui_parent)
coins_text = Text(text=f'Coins: {coins}', position=(-0.85, 0.38), scale=2, color=color.yellow, parent=ui_parent)
timer_text = Text(text=f'Time: {int(timer)}', position=(0, 0.45), origin=(0,0), scale=2, parent=ui_parent)
day_text = Text(text=f'DAY: {day}', position=(-0.65, 0.45), scale=2, color=color.white, parent=ui_parent)

corral = Entity(model='quad',position=(0.0, 0.0), texture=ambar, scale=(2.2, 2.2), collider='box', z=1)
hunter = Entity(model='quad', texture=ohotnik, scale=(1.0, 1.0), z=0, collider='box')
ground = Entity(model='quad', scale=(20, 10), texture=trava, z=2)

class DeathEffect(Entity):
    def __init__(self, pos):
        super().__init__(position=pos)
        for _ in range(6):
            p = Entity(model='circle', color=color.red, scale=0.1, position=pos)
            p.animate_position(p.position + Vec3(random.uniform(-1,1), random.uniform(-1,1), 0), duration=0.3,z=0)
            p.animate_scale(0, duration=0.3,z=1)
            destroy(p, delay=0.3)
        destroy(self, delay=0.4)

shot_sound = Audio('vystrely-multyasnye-iz-ruzjya.mp3', autoplay=False, volume=0.6)
shop_sound = Audio('b434b29f55e0bd8.mp3', autoplay=False, volume=0.6)

class Bullet(Entity):
    def __init__(self, pos, direction):
        super().__init__(model='circle', color=color.yellow, scale=0.15, position=pos, collider='sphere', z=0)
        self.direction = direction

    def update(self):
        self.position += self.direction * 15 * time.dt
        if self.position.length() > 20: destroy(self)
        hit = self.intersects()
        if hit.hit and isinstance(hit.entity, Wolf):
            w = hit.entity
            w.hp -= 1
            w.health_bar.update_bar(w.hp)
            if w.hp <= 0:
                global coins
                coins += w.reward
                coins_text.text = f'Coins: {coins}'
                destroy(w)
            destroy(self)



class HealthBar(Entity):
    def __init__(self, target, max_hp):
        super().__init__(model='quad', color=color.red, scale=(0.8, 0.1), y=0.6, parent=target)
        self.bg = Entity(model='quad', color=color.black, scale=(1, 1.1), z=0.01, parent=self)
        self.max_hp = max_hp

    def update_bar(self, current_hp):
        self.scale_x = (current_hp / self.max_hp) * 0.8
        if current_hp <= 0: destroy(self)
        
class Wolf(Entity):
    def __init__(self, is_big=False):
        angle = random.uniform(0, math.pi * 2)
        self.max_hp = 3 if is_big else 1
        self.hp = self.max_hp
        self.reward = 30 if is_big else 10
        self.move_speed = (wolf_speed * 0.2) if is_big else wolf_speed
        current_texture = big_v if is_big else volk
        current_scale = (1.6, 1.2) if is_big else (1, 0.8)

        super().__init__(
        model='quad',
        texture=current_texture,
        scale=current_scale,
        position=(math.cos(angle)*16, math.sin(angle)*16, 0),
        collider='box'
        )

        
        self.health_bar = HealthBar(self, self.max_hp)



    def update(self):
        if not game_active: return
        self.position += (Vec3(0,0,0) - self.position).normalized() * wolf_speed * time.dt
        
        hit_info = self.intersects()
        if hit_info.hit and (hit_info.entity == corral or hit_info.entity == hunter):
            global lives
            lives -= 1
            lives_text.text = f'HP: {lives}'
            camera.shake(duration=0.1, magnitude=1)
            destroy(self)

#Магазин 
shop_panel = Entity(parent=camera.ui, model='quad', scale=(0.7, 0.7), color=color.black90, enabled=False, z=-1)
Text("NIGHT MARKET", parent=shop_panel, y=0.4, origin=(0,0), scale=2)

def buy_hp():
    global coins, lives
    if coins >= 300:
        coins -= 300
        lives += 1
        lives_text.text = f'HP: {lives}'
        coins_text.text = f'Coins: {coins}'
        shop_sound.play()

def buy_fire_rate():
    global coins, fire_rate
    if coins >= 100:
        coins -= 100
        fire_rate = max(0.04, fire_rate - 0.025)
        coins_text.text = f'Coins: {coins}'
        shop_sound.play()

multishot_cost = 150

def buy_multishot():
    global coins, bullet_count,multishot_cost
    if coins >= multishot_cost:
        coins -= multishot_cost
        bullet_count += 1
        coins_text.text = f'Coins: {coins}'
        multishot_cost *= 2
        shop_sound.play()
        multishot_button.text = f'Multishot ({multishot_cost})'
        coins_text.text = f'Coins: {coins}'


Button(text='Heal +1 HP (300c)', color=color.red, scale=(0.5, 0.1), parent=shop_panel, y=0.2, on_click=buy_hp)
Button(text='Fire Rate (100c)', color=color.azure, scale=(0.5, 0.1), parent=shop_panel, y=0.05, on_click=buy_fire_rate)

multishot_button = Button(
    text=f'Multishot ({multishot_cost})', 
    color=color.orange, 
    scale=(0.5, 0.1), 
    parent=shop_panel, 
    y=-0.1, 
    on_click=buy_multishot)

Button(text='START NEXT DAY', color=color.green, scale=(0.5, 0.12), parent=shop_panel, y=-0.3, on_click=lambda: start_new_day())

def start_new_day():
    global day, timer, game_active, wolf_speed, spawn_rate, boss_spawned
    day += 1
    boss_spawned = False
    day_text.text = f'DAY: {day}'
    if day != 5 :timer = 30 
    else : timer = 60
    wolf_speed += 0.25
    spawn_rate = max(0.3, spawn_rate - 0.2)
    shop_panel.enabled = False
    game_active = True



def update():
    global timer, last_shot, game_active
    if not game_active: return
    
    #ПОВОРОТ ОХОТНИКА

    mouse_pos = mouse.position
    target_pos = Vec3(mouse_pos.x * 20, mouse_pos.y * 12, 0) 
    hunter.look_at_2d(target_pos)
    hunter.rotation_z -= 90 
    timer -= time.dt
    timer_text.text = f'{int(max(0, timer))}s'

    if mouse.left and time.time() - last_shot > fire_rate:
        shot_sound.play()
        
        mouse_pos_3d = Vec3(mouse.position[0] * 18, mouse.position[1] * 10, 0)
        base_dir = (mouse_pos_3d - hunter.position).normalized()
        
        for i in range(bullet_count):
            angle = math.radians((i - (bullet_count-1)/2) * 12)
            dx = base_dir.x * math.cos(angle) - base_dir.y * math.sin(angle)
            dy = base_dir.x * math.sin(angle) + base_dir.y * math.cos(angle)
            Bullet(hunter.position, Vec3(dx, dy, 0))
        last_shot = time.time()

    if timer <= 0:
        game_active = False; shop_panel.enabled = True
        for w in [e for e in scene.entities if isinstance(e, Wolf)]: destroy(w)
    if lives <= 0: Text("GAME OVER", scale=5, origin=(0,0), color=color.red); application.pause()


background_music = Audio(
    '48bb90af8e1e401.mp3', 
    loop=True,        
    autoplay=True,     
    volume=0.5)

boss_spawned = False

class Boss(Wolf):
    def __init__(self):
        super().__init__(is_big=True)
        self.scale = (3, 2,5) # Реально огромный
        self.max_hp = 50     # Живучий
        self.hp = self.max_hp
        self.reward = 500
        self.move_speed = 0.2 # Очень медленный
        self.color = color.red # Чтобы выделялся
        self.health_bar.update_bar(self.hp)

    def update(self):
        if not game_active: return
        self.position += (Vec3(0,0,0) - self.position).normalized() * self.move_speed * time.dt
        
        # Если босс дошел — это мгновенный проигрыш 
        hit_info = self.intersects()
        if hit_info.hit and (hit_info.entity == corral or hit_info.entity == hunter):
            global lives
            lives = 0 
            lives_text.text = f'HP: {lives}'
            destroy(self)

def spawner():
    global boss_spawned
    if game_active:
        if day == 5:
            if not boss_spawned:
                Boss()
                boss_spawned = True
                # В 5-й день обычные волки не спавнятся 
        else:
            Wolf(is_big=(day > 2 and random.random() < 0.3))
            boss_spawned = False 
            
    invoke(spawner, delay=spawn_rate)

spawner(); app.run()

