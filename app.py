import os
import struct
import sys

import moderngl
import pygame

import game

data = os.path.join(os.path.dirname(__file__), 'data')
shaders = os.path.join(os.path.dirname(__file__), 'shaders')

game.init()

pygame.mixer.init()
music = pygame.mixer.Sound(os.path.join(data, 'raving-energy.ogg'))
noise = pygame.mixer.Sound(os.path.join(data, 'breaking-bottle.ogg'))
music.set_volume(0.5)
noise.set_volume(0.5)

ctx = moderngl.get_context()

for name in os.listdir(shaders):
    with open(os.path.join(shaders, name)) as f:
        ctx.shaders[name] = f.read()

size = pygame.display.get_window_size()


def make_screen(lines):
    font = pygame.font.Font(None, 64)
    surface = pygame.Surface(size)
    for i, line in enumerate(lines):
        text = font.render(line, True, 'white')
        surface.blit(text, ((size[0] - text.get_width()) // 2, size[1] // 2 - 40 * len(lines) + i * 80))
    return ctx.texture(size, 'rgba8unorm', pygame.image.tobytes(surface, 'RGBA', True))


start_screen = make_screen(['Click to Start'])
paused_screen = make_screen(['Paused', 'press [ENTER] to continue', 'press [ESCAPE] to exit'])
ctx.screen.size = size
image = ctx.texture((size[0] + 80, size[1] + 80), 'rgba8unorm')
depth = ctx.texture((size[0] + 80, size[1] + 80), 'depth24plus')
pick = ctx.texture((size[0] + 80, size[1] + 80), 'r32sint')
framebuffer = ctx.framebuffer([image, pick, depth])
scene_framebuffer = ctx.framebuffer([image, depth])

tube_vertex_buffer = ctx.buffer(open(os.path.join(data, 'tube.bin'), 'rb').read())
uniform_buffer = ctx.buffer(size=80)

cube_vertex_buffer = ctx.buffer(open(os.path.join(data, 'cube.bin'), 'rb').read())
cube_instance_buffer = ctx.buffer(size=16384)
particle_instance_buffer = ctx.buffer(size=16384)

pipeline = ctx.pipeline(
    'tube.vert',
    'tube.frag',
    uniform_buffers={'Common': 0},
    vertex_array=ctx.vertex_array(tube_vertex_buffer.bind('3f 3f', 0, 1)),
    framebuffer=scene_framebuffer,
    resources=ctx.resources(uniform_buffers={0: uniform_buffer}),
    vertices=tube_vertex_buffer.size // 24,
    instances=2,
    depth_test=True,
)

cube_pipeline = ctx.pipeline(
    'cube.vert',
    'cube.frag',
    uniform_buffers={'Common': 0},
    vertex_array=ctx.vertex_array([
        *cube_vertex_buffer.bind('3f 3f', 0, 1),
        *cube_instance_buffer.bind('3f 4f 3f /i', 2, 3, 4),
    ]),
    framebuffer=framebuffer,
    resources=ctx.resources(uniform_buffers={0: uniform_buffer}),
    vertices=cube_vertex_buffer.size // 24,
    depth_test=True,
)

particle_pipeline = ctx.pipeline(
    'particle.vert',
    'particle.frag',
    uniform_buffers={'Common': 0},
    vertex_array=ctx.vertex_array([
        *cube_vertex_buffer.bind('3f 3f', 0, 1),
        *particle_instance_buffer.bind('3f 4f 3f /i', 2, 3, 4),
    ]),
    framebuffer=scene_framebuffer,
    resources=ctx.resources(uniform_buffers={0: uniform_buffer}),
    vertices=cube_vertex_buffer.size // 24,
    depth_test=True,
)

postprocessing = ctx.pipeline(
    'postprocessing.vert',
    'postprocessing.frag',
    samplers={'Texture': 0},
    uniforms={
        'position': 'vec2',
        'time': 'float',
        'warping': 'int',
    },
    vertex_array=ctx.empty_vertex_array,
    framebuffer=ctx.screen,
    resources=ctx.resources(samplers={0: ctx.sampler(image)}),
    vertices=3,
    viewport=(0, 0, *size),
)
postprocessing['position'] = (0.0, 0.0)
postprocessing['time'] = 0.0
postprocessing['warping'] = 0


class g:
    explosion_start = 0.0
    frame = 0
    state = 'start'


def frame():
    mousepress = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        enter = event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN
        click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1

        if g.state == 'start':
            if escape and sys.platform != 'emscripten':
                pygame.quit()
                raise SystemExit
            if enter or click:
                g.state = 'play'
                music.play(loops=-1)

        elif g.state == 'paused':
            if escape and sys.platform != 'emscripten':
                pygame.quit()
                raise SystemExit
            if escape:
                pygame.mixer.unpause()
                pygame.mixer.stop()
                g.state = 'start'
            if enter or click:
                pygame.mixer.unpause()
                g.state = 'play'

        elif escape:
            pygame.mixer.pause()
            g.state = 'paused'

        elif click:
            mousepress = True

    if g.state != 'play':
        ctx.start_frame()
        ctx.copy_texture(start_screen if g.state == 'start' else paused_screen, ctx.screen)
        ctx.end_frame()
        pygame.display.flip()
        return

    mx, my = pygame.mouse.get_pos()
    mx = min(max(int(mx), 0), size[0] - 1)
    my = min(max(int(my), 0), size[1] - 1)
    my = size[1] - my - 1
    now = g.frame / 60.0
    g.frame += 1

    ctx.start_frame()
    framebuffer.clear()
    camera = moderngl.camera((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), aspect=size[0] / size[1])
    uniform_buffer.write(struct.pack('64s1f1f8x', camera, now * 0.2 % 1.0, now * 1.2))
    pipeline.run()
    game.update()
    count, bones = game.bones()
    cube_instance_buffer.write(bones)
    cube_pipeline.instances = count
    cube_pipeline.run()
    count, particles = game.particles()
    particle_instance_buffer.write(particles)
    particle_pipeline.instances = count
    particle_pipeline.run()
    if mousepress:
        postprocessing['position'] = (mx, my)
    postprocessing['time'] = now - g.explosion_start
    postprocessing['warping'] = now - g.explosion_start < 1.0
    postprocessing.run()
    if mousepress:
        picked = pick.read((1, 1), offset=(mx + 40, my + 40))
        picked = struct.unpack('i', picked)[0]
        if picked:
            noise.play()
            game.explode(picked & 0xff)
            g.explosion_start = now
    ctx.end_frame()
    pygame.display.flip()
