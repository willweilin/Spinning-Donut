from math import cos, sin, tau, sqrt
from shutil import get_terminal_size
from time import perf_counter, sleep

shades = "·,-~:;=!*#$@"

def circle(n):
    return [(cos(tau*i/n), sin(tau*i/n)) for i in range(n)]

# Sweep a unit circle centered at (2, 0) around the y-axis.
points = []
ring = circle(520)
for u, v in circle(96):
    r = 2 + u
    for c, s in ring:
        points.append(((r*c, v, r*s), (u*c, v, u*s)))  # point, normal

def frame(t):
    A, B = 1 + 1.2*t, 0.6*t
    ca, sa, cb, sb = cos(A), sin(A), cos(B), sin(B)

    def rotate(x, y, z):
        y, z = y*ca - z*sa, y*sa + z*ca  # around x
        x, y = x*cb - y*sb, x*sb + y*cb  # around z
        return x, y, z

    w, h = get_terminal_size()
    scale = 0.8 * min(w/2, h, 32)
    screen = [[' '] * w for _ in range(h)]
    depth = [[0] * w for _ in range(h)]
    for point, normal in points:
        x, y, z = rotate(*point)
        d = 1 / (6 + z)
        col = int(w/2 + 2*scale*x*d)
        row = int(h/2 - scale*y*d)
        if d > depth[row][col]:
            depth[row][col] = d
            _, ny, nz = rotate(*normal)
            light = max(0, (ny - nz) / sqrt(2))
            screen[row][col] = shades[round(light * (len(shades)-1))]
    return '\n'.join(''.join(row) for row in screen)

if __name__ == '__main__':
    print('\033[?1049h\033[?25l', end='')  # alternate screen, hide cursor
    start = perf_counter()
    try:
        while True:
            now = perf_counter()
            print('\033[H' + frame(now - start), end='', flush=True)
            sleep(max(0, 1/30 - (perf_counter() - now)))
    except KeyboardInterrupt:
        pass
    finally:
        print('\033[?25h\033[?1049l', end='', flush=True)
