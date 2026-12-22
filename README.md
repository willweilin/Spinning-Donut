# Spinning Donut

A 3D donut drawn entirely with text. [donut.py](donut.py) builds a ring from circles, turns it around two axes and chooses a character for each patch of light and shadow. It runs in a terminal with Python and uses only the standard library.
![Image description](Demo.png)
See the live demo [here](https://willweilin.github.io/Spinning-Donut/)
 or open this URL in your browser.
```
https://willweilin.github.io/Spinning-Donut/
```

### For beginners

Clone the repository directly through VS Code.

1. Select **Clone Git Repository**.
2. Paste the repository URL.
```
https://github.com/willweilin/Spinning-Donut.git
```
3. Choose where you want to save the project.
4. Click **Open** when prompted.

Once opened, navigate to **Terminal → New Terminal** or <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>`</kbd>and run:

```bash
python donut.py
```

Press `Ctrl + C` to stop the animation.

## For intermediates

Open **Terminal** on a Mac, **PowerShell** on Windows, or **Terminal → New Terminal** in VS Code. Run these commands one line at a time. Press Enter after each line.

### 1. Get the code

If you already have the project open in VS Code, skip to step 2. Otherwise, check that [Git](https://git-scm.com/downloads) is installed with `git --version`. Then run these commands from the folder where you want the project to live.

```sh
git clone https://github.com/willweilin/Spinning-Donut.git
cd /path to your chosen folder/
```

`git clone` downloads a copy of the project. `cd` moves your terminal into that folder. You only need to clone once.

**Without Git**, open the [repository](https://github.com/willweilin/Spinning-Donut), choose **Code → Download ZIP**, unzip it and open the extracted folder in VS Code. Open a new terminal there.

### 2. Start the animation

Use the pair of commands for your system. The first checks your Python version. The second starts the donut.

**macOS or Linux**

```sh
python --version
python donut.py
```

**Windows**

```powershell
py --version
py donut.py
```

If the version check fails, install [Python 3](https://www.python.org/downloads/) and reopen your terminal. There is nothing to install with `pip`.

**Press Ctrl+C to stop**, including on a Mac. Your previous terminal screen should return. To run it again, use the same start command in the project folder.

## Change the animation

Open `donut.py`. Stop the animation, search for the line you want to change with **⌘F** or **Ctrl+F**, edit it, save and run the file again. Change one thing at a time so you can see its effect.

### First experiment — slow the spin

Find this line inside `frame(t)`.

```python
    A, B = 1 + 1.2*t, 0.6*t
```

Replace it with this line, keeping the four spaces at the start.

```python
    A, B = 1 + 0.6*t, 0.3*t
```

Both axes now rotate at half speed. The frame rate stays the same. To see what each axis does, try `A, B = 1 + 1.2*t, 0` for tilt alone or `A, B = 1, 0.6*t` for spin alone.

### Make it bigger and more detailed

First enlarge the terminal window. A smaller font fits more rows and columns into the same space. The original code stops growing at 32 rows or 64 columns, whichever limit it reaches first.

For a terminal with at least **96 columns and 48 rows**, change these three lines in place. They appear in different parts of the file.

| Find                              | Replace with                      | What changes                  |
| --------------------------------- | --------------------------------- | ----------------------------- |
| `scale = 0.8 * min(w/2, h, 32)` | `scale = 0.8 * min(w/2, h, 48)` | Raises the size limit by 50%. |
| `ring = circle(520)`            | `ring = circle(780)`            | Adds points around the hole.  |
| `for u, v in circle(96):`       | `for u, v in circle(144):`      | Adds points around the tube.  |

That gives 112,320 samples per frame. If the animation stutters, restore the two sample counts first. More samples fill gaps, but each terminal cell can still show only one character.

### Other useful settings

| Find                         | Try                      | Effect                                                      |
| ---------------------------- | ------------------------ | ----------------------------------------------------------- |
| `r = 2 + u`                | `r = 1.6 + u`          | Moves the tube toward the center, shrinking the hole.       |
| `d = 1 / (6 + z)`          | `d = 1 / (8 + z)`      | Moves the donut farther away, making it smaller.            |
| `shades = "·,-~:;=!*#$@"` | `shades = ".:-=+*#%@"` | Changes the shading. Order characters from faint to dense.  |
| `1/30` in `sleep(...)`   | `1/20`                 | Targets 20 frames per second, reducing the work per second. |

The original projection assumes every point fits on screen. If you experiment with a larger ring, a closer camera or a larger scale multiplier, add this check **immediately after** the `row = int(...)` line, at the same indentation.

```python
        if not (0 <= col < w and 0 <= row < h):
            continue
```

This skips points that would fall outside the grid. Keep the camera distance larger than the donut's outer radius, which is 3 by default. The check happens after division, so it cannot prevent division by zero.

## Build the donut

The program builds the surface **once**. Each call to `frame(t)` rotates those original points, projects them onto the screen and lights the visible ones. The loop at the bottom keeps asking for the next frame.

### 1. Draw a circle

A circle of radius 1 has coordinates $(\cos\theta,\sin\theta)$. A full turn is $2\pi$ radians, called `tau` in Python. To get $n$ equally spaced points, divide that turn into $n$ equal steps.

$$
\theta_i = \frac{2\pi i}{n}, \qquad i=0,1,\ldots,n-1
$$

```python
def circle(n):
    return [(cos(tau*i/n), sin(tau*i/n)) for i in range(n)]
```

For example, `circle(4)` visits the right, top, left and bottom of the circle. Python stores each pair of coordinates in a tuple. The square brackets collect those tuples into a list.

### 2. Sweep the circle around an axis

Imagine sketching a circle in the $xy$-plane and using **Revolve** in a CAD program. Place its center 2 units to the right of the origin. Revolve it around the $y$-axis. The resulting surface is a **torus**.

Two independent angles locate a point on that surface. The angle $\theta$ moves around the small tube. The angle $\phi$ travels around the central hole.

```python
points = []
ring = circle(520)
for u, v in circle(96):
    r = 2 + u
    for c, s in ring:
        points.append(((r*c, v, r*s), (u*c, v, u*s)))
```

Here $(u,v)=(\cos\theta,\sin\theta)$ and $(c,s)=(\cos\phi,\sin\phi)$. The distance to the $y$-axis is $r=2+u$. Its smallest value is 1 and its largest is 3. Rotating that distance in the $xz$-plane gives the position $P$.

$$
P = (r\cos\phi,\ \sin\theta,\ r\sin\phi)
$$

The second tuple is the **surface normal**, a unit arrow pointing out of the tube. Subtract the small circle's center $C$ from the point $P$ to find it.

$$
C=(2c,0,2s), \qquad \mathbf n=P-C=(uc,v,us)
$$

Each of the $96\times520=49{,}920$ entries now holds a position and a normal. The position tells us where to draw. The normal tells us how bright to draw it.

### 3. Tilt the donut, then turn it

For an angle $\alpha$, rotating a pair of coordinates $(p,q)$ in a plane gives

$$
(p',q')=(p\cos\alpha-q\sin\alpha,\ p\sin\alpha+q\cos\alpha).
$$

A rotation around $x$ leaves $x$ alone, so the first line rotates the pair $(y,z)$. A rotation around $z$ then acts on $(x,y)$ using the new $y$.

```python
    def rotate(x, y, z):
        y, z = y*ca - z*sa, y*sa + z*ca
        x, y = x*cb - y*sb, x*sb + y*cb
        return x, y, z
```

`ca` and `sa` are the cosine and sine of angle $A$. `cb` and `sb` do the same for $B$. Python evaluates both expressions on the right before updating either coordinate. The call `rotate(*point)` unpacks the three coordinates into `rotate(x, y, z)`.

The angles depend on elapsed time $t$ in seconds.

$$
A(t)=1+1.2t, \qquad B(t)=0.6t
$$

The initial tilt is 1 radian. A full turn around $x$ takes $2\pi/1.2\approx5.24$ seconds. A full turn around $z$ takes about 10.47 seconds.

### 4. Project the surface onto a flat screen

Hold a coin at arm's length, then move it closer. Its apparent size grows. The program creates that same effect by dividing by the distance from the camera.

The three triangles in the drawing have the same slope, $1/2=2/4=3/6$. This is why a point's projected height is proportional to its height divided by its depth. The illustration uses simple distances. In the program the center of the donut is 6 units from the camera.

```python
        d = 1 / (6 + z)
        col = int(w/2 + 2*scale*x*d)
        row = int(h/2 - scale*y*d)
```

With terminal width $w$, height $h$ and scale $S$, the coordinates before conversion to whole cells are

$$
\text{column}=\frac{w}{2}+\frac{2Sx}{6+z},
\qquad
\text{row}=\frac{h}{2}-\frac{Sy}{6+z}.
$$

The halves center the image. The factor of 2 compensates for characters being roughly twice as tall as they are wide. The minus sign accounts for row numbers increasing downward.

### 5. Keep the closest point

Two points along the same ray can land in one cell. To decide which one you see, the program creates two grids. `screen` holds characters and `depth` remembers the largest inverse depth seen at each cell.

```python
        if d > depth[row][col]:
            depth[row][col] = d
```

In the ray diagram, the near point has inverse depth $1/4$ and the far point has $1/6$. Since $1/4>1/6$, the near point wins regardless of which point the loop visits first. This is called **depth buffering**.

### 6. Turn light into characters

Imagine a light above the viewer. A patch facing it directly looks bright. As the patch tilts away, the same light spreads over more surface area. Rotate the normal with the point, then measure its alignment with the direction toward the light.

$$
\mathbf L=\frac{(0,1,-1)}{\sqrt{2}},
\qquad I=\max(0,\mathbf n'\cdot\mathbf L)
=\max\left(0,\frac{n'_y-n'_z}{\sqrt{2}}\right)
$$

The dot product of these unit vectors equals the cosine of the angle between them. `max(0, ...)` keeps the brightness from becoming negative.

```python
            _, ny, nz = rotate(*normal)
            light = max(0, (ny - nz) / sqrt(2))
            screen[row][col] = shades[round(light * (len(shades)-1))]
```

The light has no $x$ component, so the code ignores the first value with `_`. With 12 characters, brightness 0 selects index 0 (`·`) and brightness 1 selects index 11 (`@`).

## Trace one character

Here is what happens at time $t=0$ in an **80-column, 24-row** terminal. Python numbers rows and columns from zero.

1. The first point has $\theta=\phi=0$, so $P=(3,0,0)$ and $\mathbf n=(1,0,0)$. The initial rotation around $x$ leaves both unchanged.
2. The scale is $0.8\times24=19.2$. The inverse depth is $1/6$. The point lands at column $\lfloor40+2\times19.2\times3/6\rfloor=59$ and row 12.
3. Its brightness is zero, so the program first writes `·`.
4. A later point lands in that same cell with inverse depth about 0.1993. It is closer than the first point at 0.1667. Its brightness of about 0.288 selects index 3, replacing the dot with `~`.

You can check the final character yourself. Run `python3` (or `py` on Windows) in the project folder, then enter these lines at the Python prompt.

```python
import donut
donut.get_terminal_size = lambda: (80, 24)
print(donut.frame(0).splitlines()[12][59])
exit()
```

This temporarily fixes the grid size for the experiment. The file on disk stays unchanged.

## How the animation loop works

`frame(t)` joins the rows into a single string. The final block runs only when you start the file directly. That is why `import donut` in the experiment above lets you examine a single frame.

| Code                                             | What you see                                                                   |
| ------------------------------------------------ | ------------------------------------------------------------------------------ |
| `\033[?1049h` and `\033[?25l`                | The terminal opens a temporary screen and hides the cursor.                    |
| `frame(now - start)`                           | The program draws the donut at the current elapsed time.                       |
| `\033[H` and `flush=True`                    | The cursor returns to the top left and the next frame appears immediately.     |
| `sleep(max(0, 1/30 - (perf_counter() - now)))` | The program waits for the unused part of a 33.3 ms frame.                      |
| `except KeyboardInterrupt` and `finally`     | Ctrl+C ends the loop, restores the cursor and brings back the previous screen. |

If drawing takes 20 ms, the program waits about 13.3 ms. If drawing takes 40 ms, it skips the wait. Because the angles use elapsed time, fewer frames make the motion look less smooth while preserving the rotation speed.

## Troubleshooting

| What you see                               | What to try                                                                                                                         |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| `can't open file` or `No such file`    | Run `ls` on macOS or Linux, or `dir` on Windows. The list should include `donut.py`. Open the terminal in that folder.        |
| Frames stack or escape codes appear        | Use a terminal that supports ANSI commands, such as VS Code's **Terminal** panel or Windows Terminal. Avoid the Output panel. |
| The donut looks tiny                       | Expand the terminal, reduce the font size and raise the `32` cap as described above.                                              |
| Gaps appear after zooming in               | Increase the two `circle(...)` counts, or reduce the scale cap.                                                                   |
| `IndexError` after changing the geometry | Restore the original radius, camera distance and scale. Add the bounds check above before experimenting again.                      |
| The cursor disappears after a forced stop  | On macOS or Linux, type `reset` and press Enter. You can also open a fresh terminal.                                              |

## Further reading

Andy Sloane's [Donut math](https://www.a1k0n.net/2011/07/20/donut-math.html) explains the original C animation. This Python version uses the same geometric ideas with a resizable terminal grid and time-based rotation.
