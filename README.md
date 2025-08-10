# Cosmic Unicorn Ray Marching Renderer

A real-time ray marching renderer that creates stunning 3D animations on the Pimoroni Cosmic Unicorn LED matrix.

Check out this blog post for more info: [https://www.coded-aesthetics.com/posts/ray-marching-cosmic-unicorn/](https://www.coded-aesthetics.com/posts/ray-marching-cosmic-unicorn/)

![ezgif-6a87ddae8c0d19.gif](bling/ezgif-6a87ddae8c0d19.gif)

## Overview

This project implements a complete ray marching pipeline split between a PC pre-renderer and a Pico W player:

- **PC Script** (`render_pc.py`): Renders complex 3D scenes with multiple spheres, dual light sources, and realistic lighting
- **Pico Script** (`player_pico.py`): Plays back pre-rendered animations with customizable color gradients

## Features

- ✅ **Ray marching** with signed distance fields (SDFs)
- ✅ **Multiple animated spheres** with organic smooth unions
- ✅ **Dual light sources** with diffuse and specular lighting
- ✅ **Real-time preview** mode for development
- ✅ **Customizable color gradients** on the Pico
- ✅ **Performance optimized** for smooth 30fps playback

## Hardware Requirements

- **Pimoroni Cosmic Unicorn** (32x32 RGB LED matrix)
- **Raspberry Pi Pico W** with MicroPython firmware
- **PC with Python 3.7+** for rendering

## Software Requirements

### PC Requirements
```bash
pip install pygame  # For preview mode
```

### Pico Requirements
- MicroPython firmware for Cosmic Unicorn
- Pimoroni libraries (cosmic, picographics)

## Quick Start

### 1. Clone and Setup
```bash
git clone <repository-url> cosmic-unicorn-raymarcher
cd cosmic-unicorn-raymarcher
```

### 2. Generate Animation Frames (PC)
```bash
# Preview mode (development)
python render_pc.py --mode preview

# Render 60 frames to files
python render_pc.py --mode render --frames 60
```

### 3. Upload to Pico (see detailed instructions below)

### 4. Run on Cosmic Unicorn
Copy `player_pico.py` as `main.py` to your Pico and it will start automatically.

## Detailed Setup Instructions

### Step 1: Install Thonny IDE

1. Download and install [Thonny](https://thonny.org/)
2. Launch Thonny
3. Go to `Tools > Options > Interpreter`
4. Select "MicroPython (Raspberry Pi Pico)"
5. Choose the correct serial port for your Pico W

### Step 2: Install MicroPython on Pico W

1. Download the latest Cosmic Unicorn MicroPython firmware from [Pimoroni releases](https://github.com/pimoroni/pimoroni-pico/releases)
2. Hold the BOOTSEL button while plugging in your Pico W
3. Drag and drop the `.uf2` file to the RPI-RP2 drive
4. The Pico will reboot with MicroPython installed

### Step 3: Verify Pico Connection

In Thonny's shell (bottom panel), you should see:
```
>>> 
```

Test the connection:
```python
>>> print("Hello from Cosmic Unicorn!")
>>> from cosmic import CosmicUnicorn
>>> cosmic = CosmicUnicorn()
```

### Step 4: Upload Animation Files

#### Method 1: Using Thonny (Recommended)

1. **Generate frames first**:
   ```bash
   python render_pc.py --mode render --frames 60
   ```

2. **In Thonny**, open the Files panel (`View > Files`)
3. You'll see two sections:
   - **"This computer"** (left): Your PC files
   - **"Raspberry Pi Pico"** (right): Pico's filesystem

4. **Navigate** to your project folder on the left side
5. **Navigate** to the `animation_frames` folder
6. **Select all .dat files** (Ctrl+A or Cmd+A)
7. **Right-click** and choose "Upload to /"
8. **Wait** for all 60 files to upload (this may take a few minutes)

#### Method 2: Batch Upload Script

Create this helper script and run it in Thonny while connected:

```python
# Run this in Thonny's shell while connected to Pico
import os

# Check available space first
statvfs = os.statvfs('/')
free_kb = (statvfs[0] * statvfs[3]) / 1024
print(f"Available space: {free_kb:.0f} KB")
print("Animation files need ~60 KB")

# List uploaded frames
frames = [f for f in os.listdir() if f.startswith('frame_') and f.endswith('.dat')]
print(f"Found {len(frames)} frame files on Pico")
```

### Step 5: Upload Player Script

1. **In Thonny**, open `player_pico.py` from your project folder
2. **Save As** to the Pico with filename `main.py`
3. **Or** use the upload button in Thonny's toolbar

### Step 6: Configure Colors (Optional)

Edit the color configuration in `player_pico.py`:

```python
# Choose your color scheme:
COLOR_1 = (0, 0, 0)        # Black
COLOR_2 = (0, 255, 255)    # Cyan

# Other options:
# COLOR_1 = (128, 0, 128)    # Purple to yellow
# COLOR_2 = (255, 255, 0)
# 
# COLOR_1 = (255, 0, 0)      # Red to white
# COLOR_2 = (255, 255, 255)
```

### Step 7: Run the Animation

1. **Reset** your Pico W (Ctrl+D in Thonny or press the reset button)
2. The animation should start automatically
3. **Controls**:
   - **Brightness Up/Down**: Physical buttons on Cosmic Unicorn
   - **A/B/C/D buttons**: Pause/resume animation

## Development Workflow

### 1. Develop on PC
```bash
# Real-time preview while coding
python render_pc.py --mode preview
```

### 2. Modify Scene
Edit the `create_scene()` function in `render_pc.py`:
```python
def create_scene(current_time):
    def scene_sdf(p):
        # Add your spheres, planes, etc. here
        sphere1 = sdf_sphere(Vec3(0, 0, 0), 1.0)
        # ... more objects
        return sphere1(p)  # or combined scene
```

### 3. Render Final Animation
```bash
python render_pc.py --mode render --frames 60
```

### 4. Upload and Test
Use Thonny to upload new `.dat` files and test on hardware.

## Troubleshooting

### "No animation frames found!"
- Verify `.dat` files are in Pico's root directory
- Check file names: `frame_000.dat`, `frame_001.dat`, etc.
- Use `os.listdir()` in Thonny to see what files are on the Pico

### Animation is too slow/fast
- Adjust `FRAME_DELAY` in `player_pico.py`
- Default: `0.033` (30fps), try `0.05` (20fps) for slower

### Out of space on Pico
- Reduce frame count: `--frames 30`
- Delete old files: `os.remove('filename')` in Thonny
- Check space: Use the disk usage script in the README

### Colors look wrong
- Verify `COLOR_1` and `COLOR_2` values
- RGB values should be 0-255
- Test different color schemes

### Thonny connection issues
- Check COM port in Tools > Options > Interpreter
- Try unplugging and reconnecting the Pico
- Press Ctrl+C then Ctrl+D to restart MicroPython

## Project Structure

```
cosmic-unicorn-raymarcher/
├── README.md              # This file
├── render_pc.py           # PC renderer (preview & file generation)
├── player_pico.py         # Pico player script
├── animation_frames/      # Generated .dat files (created by render_pc.py)
│   ├── frame_000.dat
│   ├── frame_001.dat
│   └── ...
├── .gitignore
└── requirements.txt
```

## Technical Details

### Ray Marching Algorithm
- **Signed Distance Fields (SDFs)**: Mathematical functions defining 3D shapes
- **Ray Marching**: Iterative process to find surface intersections
- **Smooth Union**: Organic blending between objects
- **Surface Normals**: Calculated via finite differences for lighting

### Scene Composition
```python
# Multiple animated spheres
sphere1 = sdf_sphere(Vec3(0, math.sin(t*π) * 1.5, 0), 1.5)
sphere2 = sdf_sphere(Vec3(-1, math.sin((t-1.2)*π) * 1.2, -1), 0.75)
# ... more spheres

# Smooth union for organic shapes
combined = op_smooth_union(sphere1(p), sphere2(p), smoothness)
```

### Lighting Model
- **Dual Light Sources**: Primary + secondary with different properties
- **Diffuse Lighting**: Lambertian shading based on surface normal
- **Specular Lighting**: Phong highlights with configurable shininess
- **Ambient Lighting**: Base illumination to prevent pure black shadows

### Performance Optimizations
- **Pre-computed Color LUT**: 256-entry lookup table for instant color conversion
- **Binary Frame Format**: 1KB per frame, direct brightness values
- **Reduced Iterations**: Optimized ray marching steps for Pico W performance

## Customization Guide

### Adding New Shapes
```python
# In create_scene() function
def create_scene(current_time):
    def scene_sdf(p):
        # Cylinder
        cylinder = lambda p: math.sqrt(p.x*p.x + p.z*p.z) - radius
        
        # Box (cube)
        def box_sdf(p, size):
            d = Vec3(abs(p.x), abs(p.y), abs(p.z)).sum(size.scale(-1))
            return max(max(d.x, d.y), d.z)
        
        # Your new shape here
        return your_shape(p)
```

### Modifying Animation
```python
# Change timing
current_time * 2.0  # Double speed
current_time * 0.5  # Half speed

# Different motion patterns
math.sin(current_time * frequency + phase)
math.cos(current_time * frequency) 
current_time % loop_duration  # Sawtooth pattern
```

### Color Schemes
```python
# Gradients in player_pico.py
COLOR_1 = (r1, g1, b1)  # Low brightness color
COLOR_2 = (r2, g2, b2)  # High brightness color

# Popular combinations:
# Fire: (0,0,0) → (255,100,0)
# Ocean: (0,50,100) → (100,200,255) 
# Neon: (128,0,128) → (0,255,255)
# Matrix: (0,50,0) → (0,255,0)
```

## Advanced Features

### Custom Camera Movement
```python
# In render_frame()
camera_pos = Vec3(
    radius * math.cos(current_time * speed),
    height + amplitude * math.sin(current_time * freq),
    radius * math.sin(current_time * speed)
)
```

### Dynamic Light Colors
```python
# Modify render_pc.py for colored lighting
light_color_1 = (1.0, 0.8, 0.6)  # Warm white
light_color_2 = (0.6, 0.8, 1.0)  # Cool blue

# Apply in lighting calculation
brightness_r = 0.1 + 0.6 * (diffuse * light_color_1[0] + diffuse_2 * light_color_2[0])
brightness_g = 0.1 + 0.6 * (diffuse * light_color_1[1] + diffuse_2 * light_color_2[1])  
brightness_b = 0.1 + 0.6 * (diffuse * light_color_1[2] + diffuse_2 * light_color_2[2])
```

## File Formats

### Frame Data Format (.dat)
- **Size**: Exactly 1024 bytes (32×32 pixels)
- **Format**: Raw binary, one byte per pixel
- **Values**: 0-255 brightness values
- **Order**: Row-major, top-to-bottom, left-to-right

### Color Lookup Table
- **Pre-computed**: All 256 possible gradient colors
- **Format**: RGB tuples (r, g, b) where each component is 0-255
- **Performance**: O(1) color lookup vs O(1) mathematical interpolation

## Contributing

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature-name`
3. **Test** your changes with preview mode
4. **Commit** changes: `git commit -am 'Add feature'`
5. **Push** to branch: `git push origin feature-name` 
6. **Create** a Pull Request

## License

MIT License - feel free to use this code in your own projects!

## Acknowledgments

- **Pimoroni**: For the amazing Cosmic Unicorn hardware
- **Ray Marching Community**: For SDF techniques and algorithms
- **Inigo Quilez**: For foundational SDF and ray marching research

---

**Happy ray marching! 🌟**
