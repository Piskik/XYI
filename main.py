"""3D «Рыбка»: небольшая игра на Python и Ursina."""
from random import randint, uniform
import math

from ursina import *

app = Ursina()
window.title = 'Рыбка — подводное приключение'
window.borderless = False
window.fullscreen = False
window.color = color.rgb(8, 42, 74)

# Подводная сцена
Sky(color=color.rgb(18, 95, 132))
scene.fog_color = color.rgb(14, 75, 105)
scene.fog_density = (65, 150)
DirectionalLight(y=8, z=-4, rotation=(35, -35, 0), color=color.rgb(190, 230, 255))
AmbientLight(color=color.rgba(120, 170, 205, 0.55))

floor = Entity(model='plane', scale=150, y=-3, color=color.rgb(12, 76, 91), collider='box')

# Декоративные кораллы и камни на дне
for _ in range(55):
    x, z = uniform(-55, 55), uniform(-55, 55)
    if abs(x) < 9 and abs(z) < 9:
        continue
    height = uniform(0.5, 2.7)
    Entity(model='sphere', position=(x, -2.3 + height / 2, z),
           scale=(uniform(.35, .9), height, uniform(.35, .9)),
           color=color.rgb(randint(65, 180), randint(75, 145), randint(65, 115)))


def make_fish(position=(0, 0, 0), scale=1, main_color=color.orange):
    """Собирает рыбку из простых 3D-фигур."""
    fish = Entity(position=position, scale=scale)
    Entity(parent=fish, model='sphere', scale=(1.5, .85, .72), color=main_color)
    Entity(parent=fish, model='cone', position=(-.95, 0, 0), rotation=(0, 0, 90),
           scale=(.75, .7, .18), color=color.yellow)
    Entity(parent=fish, model='sphere', position=(.35, .06, -.35),
           scale=(.53, .13, .36), rotation=(0, 0, 20), color=color.rgb(255, 205, 65))
    Entity(parent=fish, model='sphere', position=(.48, .18, .31),
           scale=.16, color=color.white)
    Entity(parent=fish, model='sphere', position=(.53, .18, .43),
           scale=.075, color=color.black)
    Entity(parent=fish, model='sphere', position=(.67, -.13, .29),
           scale=.07, color=color.rgb(35, 35, 40))
    return fish


player = make_fish(position=(0, 0, 0), scale=1.15)
player_speed = 8
score = 0
time_left = 60
playing = True

score_text = Text(text='Жемчужины: 0', position=(-.86, .46), scale=1.4, color=color.white)
time_text = Text(text='Время: 60', position=(.62, .46), scale=1.4, color=color.white)
hint = Text(text='WASD / стрелки — плыть   •   Собирай жемчужины!',
            origin=(0, 0), position=(0, -.46), scale=1.15, color=color.white)
message = Text(text='', origin=(0, 0), position=(0, .08), scale=2.4, color=color.white,
               background=True, enabled=False)

pearls = []
for _ in range(12):
    pearl = Entity(model='sphere', scale=.55, color=color.rgb(105, 240, 255),
                   position=(uniform(-24, 24), uniform(-1.1, 3), uniform(-24, 24)),
                   collider='sphere')
    pearl.glow = Entity(parent=pearl, model='sphere', scale=1.35,
                        color=color.rgba(70, 220, 255, 60))
    pearls.append(pearl)

# Морские ежи — их лучше обходить
hazards = []
for _ in range(9):
    hazard = Entity(model='sphere', scale=1.15,
                    color=color.rgb(215, 85, 100),
                    position=(uniform(-23, 23), uniform(-1, 2.5), uniform(-23, 23)),
                    collider='sphere')
    for angle in range(0, 360, 45):
        Entity(parent=hazard, model='cone', rotation=(0, 0, angle),
               position=(.6, 0, 0), scale=(.25, .65, .25), color=color.rgb(255, 160, 110))
    hazards.append(hazard)

camera.position = (0, 9, -16)
camera.rotation_x = 25


def finish():
    global playing
    playing = False
    message.text = f'Игра окончена!\nЖемчужин: {score}\nНажми R, чтобы начать заново'
    message.enabled = True
    hint.enabled = False


def update():
    global time_left, score
    if not playing:
        return

    move_x = held_keys['d'] - held_keys['a'] + held_keys['right arrow'] - held_keys['left arrow']
    move_z = held_keys['w'] - held_keys['s'] + held_keys['up arrow'] - held_keys['down arrow']
    movement = Vec3(move_x, 0, move_z)
    if movement.length() > 0:
        movement = movement.normalized()
        player.position += movement * player_speed * time.dt
        player.rotation_y = 90 - math.degrees(math.atan2(movement.z, movement.x))
        player.rotation_z = -move_x * 8
    player.x = clamp(player.x, -28, 28)
    player.z = clamp(player.z, -28, 28)
    player.y = .35 + math.sin(time.time() * 2.5) * .18

    camera.position = lerp(camera.position, Vec3(player.x, player.y + 9, player.z - 16), time.dt * 2.2)
    camera.look_at(player.position + Vec3(0, 0, 4))

    for pearl in pearls:
        pearl.rotation_y += time.dt * 75
        if distance(player.position, pearl.position) < 1.35:
            score += 1
            score_text.text = f'Жемчужины: {score}'
            pearl.position = (uniform(-25, 25), uniform(-1, 3), uniform(-25, 25))

    for hazard in hazards:
        hazard.rotation_y += time.dt * 30
        if distance(player.position, hazard.position) < 1.35:
            time_left = max(0, time_left - time.dt * 12)

    time_left -= time.dt
    time_text.text = f'Время: {max(0, int(time_left))}'
    if time_left <= 0:
        finish()


def input(key):
    global score, time_left, playing
    if key == 'r' and not playing:
        score, time_left, playing = 0, 60, True
        player.position = (0, 0, 0)
        for pearl in pearls:
            pearl.position = (uniform(-24, 24), uniform(-1.1, 3), uniform(-24, 24))
        message.enabled = False
        hint.enabled = True
        score_text.text = 'Жемчужины: 0'
        time_text.text = 'Время: 60'


app.run()
