import math
import os
import struct
import argparse
import sys

# Try to import pygame for preview mode
try:
    import pygame

    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

# Constants
WIDTH = 32
HEIGHT = 32
PREVIEW_SCALE = 10  # Scale factor for preview window
MAX_ITERATIONS = 48
MIN_RAY_DISTANCE_TO_OBJECT = 0.01
MAX_RAY_TRAVEL_DISTANCE = 16
TOTAL_FRAMES = 60  # One complete revolution
FPS = 30


class Vec3:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

    def len(self):
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

    def sum(self, other):
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def scale(self, n):
        return Vec3(n * self.x, n * self.y, n * self.z)

    def dot(self, other):
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other):
        return Vec3(
            self.y * other.z - other.y * self.z,
            self.z * other.x - other.z * self.x,
            self.x * other.y - other.x * self.y
        )


def normalize(vec):
    length = vec.len()
    if length == 0:
        return Vec3(0, 0, 0)
    return vec.scale(1.0 / length)


def dist_vec3(v1, v2):
    return v2.sum(v1.scale(-1.0)).len()


def reflect(v, n):
    n = normalize(n)
    return v.sum(n.scale(-v.dot(n) * 2.0))


def clamp(value, min_val, max_val):
    return max(min(value, max_val), min_val)


def mix(d0, d1, x):
    return d0 + x * (d1 - d0)


# SDF Functions
def sdf_sphere(center, radius):
    def sphere_sdf(p):
        return dist_vec3(center, p) - radius

    return sphere_sdf


def sdf_plane(normal, dist_from_origin):
    def plane_sdf(p):
        return normal.dot(p) + dist_from_origin

    return plane_sdf


def op_smooth_union(d1, d2, k):
    h = clamp(0.5 + 0.5 * (d2 - d1) / k, 0.0, 1.0)
    return mix(d2, d1, h) - k * h * (1.0 - h)


# Ray marching
def ray_march(map_func):
    def march(p, direction):
        direction = normalize(direction)
        travel_dist = 0.0

        for i in range(MAX_ITERATIONS):
            current_pos = p.sum(direction.scale(travel_dist))
            dist_to_nearest = map_func(current_pos)
            travel_dist += dist_to_nearest

            if travel_dist > MAX_RAY_TRAVEL_DISTANCE:
                break

            if dist_to_nearest < MIN_RAY_DISTANCE_TO_OBJECT:
                break

        return travel_dist

    return march


def get_normal(map_func, p):
    delta = 0.01
    vx = Vec3(delta, 0.0, 0.0)
    vy = Vec3(0.0, delta, 0.0)
    vz = Vec3(0.0, 0.0, delta)

    dx = map_func(p.sum(vx)) - map_func(p.sum(vx.scale(-1.0)))
    dy = map_func(p.sum(vy)) - map_func(p.sum(vy.scale(-1.0)))
    dz = map_func(p.sum(vz)) - map_func(p.sum(vz.scale(-1.0)))

    return normalize(Vec3(dx, dy, dz))


def diffuse_lighting(relative_light_pos):
    relative_light_pos = normalize(relative_light_pos)

    def lighting(normal):
        return max(normal.dot(relative_light_pos), 0.0)

    return lighting


def specular_lighting(relative_light_pos, shininess):
    relative_light_pos = normalize(relative_light_pos)

    def lighting(normal, view_direction):
        view_direction = normalize(view_direction)
        reflection_dir = normalize(reflect(relative_light_pos, normal))
        specular_strength = max(reflection_dir.dot(view_direction), 0.0)
        return pow(specular_strength, shininess)

    return lighting


def create_scene(current_time):
    def scene_sdf(p):
        # Static sphere at origin for clean lighting demo
        sphere1 = sdf_sphere(Vec3(0, math.sin(current_time*3.14) * 1.5, 0), 1.5)

        sphere2 = sdf_sphere(Vec3(-1, math.sin((current_time-1.2) * 3.14) * 1.2, -1), 0.75)

        sphere3 = sdf_sphere(Vec3(1, math.sin((current_time - 0.7) * -3.14) * 1.2, 0), 1.2)

        sphere4 = sdf_sphere(Vec3(math.sin((current_time - 0.7) * -3.14) * 1.2, 2.0, math.sin(current_time * 3.14) * 1.2), 0.6)


        sphere5 = sdf_sphere(Vec3(0.7, 2.0, math.sin((current_time-0.3) * 3.14) * 1.7), 0.8)

        # Optional: ground plane for more interesting lighting
        plane = sdf_plane(Vec3(0, 1, 0), 0.8)

        # Combine objects
        combined = op_smooth_union(sphere1(p), plane(p), 1.2)

        combined2 = op_smooth_union(sphere2(p), combined, 1.0)

        combined3 = op_smooth_union(sphere3(p), combined2, 0.5)


        combined4 = op_smooth_union(sphere4(p), combined3, 1.7)


        combined5 = op_smooth_union(sphere5(p), combined4, 0.9)

        return combined5

    return scene_sdf


def render_frame(current_time):
    """Render a single frame and return as list of brightness values (0-255)"""
    frame_data = []

    # Create scene
    scene = create_scene(current_time)
    ray_marcher = ray_march(scene)

    # Static camera position for consistent view
    camera_pos = Vec3(0, math.sin(current_time*3.14) * 0.8 + 0.5, -2.5)

    # Light position - one complete revolution over 60 frames
    light_angle = (current_time / 2.0) * 2 * math.pi + math.pi  # 2 seconds for full revolution
    light_pos = Vec3(
        2.0 * math.cos(light_angle),
        2.5,
        2.0 * math.sin(light_angle),
    )

    light_angle_2 = (current_time / 3.0) * -2 * math.pi  # 3 seconds, opposite direction
    light_pos_2 = Vec3(
        1.5 * math.cos(light_angle_2),
        0.5,  # Lower height
        1.5 * math.sin(light_angle_2)
    )

    # Render each pixel
    for y in range(HEIGHT):
        for x in range(WIDTH):
            # Convert screen coordinates to world coordinates
            u = (x - WIDTH / 2) * 0.12
            v = (y - HEIGHT / 2) * 0.12

            # Create ray direction pointing toward origin (static camera)
            view_dir = normalize(Vec3(u, v, 1.0))

            # Ray march
            dist = ray_marcher(camera_pos, view_dir)

            if dist < MAX_RAY_TRAVEL_DISTANCE:
                # Hit something - calculate lighting
                hit_pos = camera_pos.sum(view_dir.scale(dist))
                normal = get_normal(scene, hit_pos)

                # Calculate lighting
                light_dir = normalize(light_pos.sum(hit_pos.scale(-1.0)))
                diffuse = diffuse_lighting(light_dir)(normal)
                specular = specular_lighting(light_dir, 8.0)(normal, view_dir.scale(-1.0))

                # Calculate lighting from second light source
                light_dir_2 = normalize(light_pos_2.sum(hit_pos.scale(-1.0)))
                diffuse_2 = diffuse_lighting(light_dir_2)(normal)
                specular_2 = specular_lighting(light_dir_2, 4.0)(normal, view_dir.scale(-1.0))  # Different shininess

                # Combine lighting from both sources
                total_diffuse = diffuse + diffuse_2 * 0.6  # Second light is dimmer
                total_specular = specular + specular_2 * 0.4

                # Final brightness with ambient lighting
                brightness = 0.1 + 0.6 * total_diffuse + 0.3 * total_specular
                brightness = clamp(brightness, 0.0, 1.0)

                # Convert to 0-255 range
                pixel_value = int(brightness * 255)
            else:
                # Background
                pixel_value = 0

            frame_data.append(pixel_value)

    return frame_data


def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Ray Marching Renderer for Cosmic Unicorn')
    parser.add_argument('--mode', choices=['preview', 'render'], default='render',
                        help='Mode: preview (real-time) or render (pre-render to files)')
    parser.add_argument('--frames', type=int, default=TOTAL_FRAMES,
                        help='Number of frames to render (render mode only)')

    args = parser.parse_args()

    if args.mode == 'preview':
        preview_mode()
    else:
        render_mode(args.frames)


def preview_mode():
    """Real-time preview mode using pygame"""
    if not PYGAME_AVAILABLE:
        print("Error: pygame not available!")
        print("Install with: pip install pygame")
        return

    print("Starting real-time preview mode...")
    print("Close window or press ESC to exit")
    print("SPACE to pause/resume")

    pygame.init()

    # Create window
    window_width = WIDTH * PREVIEW_SCALE
    window_height = HEIGHT * PREVIEW_SCALE
    screen = pygame.display.set_mode((window_width, window_height))
    pygame.display.set_caption("Ray Marching Preview - Cosmic Unicorn")

    clock = pygame.time.Clock()
    running = True
    paused = False
    start_time = pygame.time.get_ticks()

    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                    if not paused:
                        start_time = pygame.time.get_ticks() - (pygame.time.get_ticks() - start_time)

        if not paused:
            # Calculate current time (loop every 2 seconds)
            current_time = ((pygame.time.get_ticks() - start_time) / 1000.0) % 2.0

            # Render frame
            frame_data = render_frame(current_time)

            # Convert to pygame surface
            surface = pygame.Surface((WIDTH, HEIGHT))
            for i, brightness in enumerate(frame_data):
                x = i % WIDTH
                y = i // WIDTH
                color = (brightness, brightness, brightness)
                surface.set_at((x, y), color)

            # Scale up and display
            scaled_surface = pygame.transform.scale(surface, (window_width, window_height))
            screen.blit(scaled_surface, (0, 0))

            # Add info text
            font = pygame.font.Font(None, 24)
            text = font.render(f"Time: {current_time:.2f}s | FPS: {clock.get_fps():.1f} | SPACE: pause | ESC: quit",
                               True, (255, 255, 0))
            screen.blit(text, (10, 10))

            pygame.display.flip()

        # Control frame rate
        clock.tick(30)

    pygame.quit()
    print("Preview mode ended")


def render_mode(num_frames):
    """Pre-render frames to files"""
    print("Pre-rendering ray marched animation...")
    print(f"Resolution: {WIDTH}x{HEIGHT}")
    print(f"Frames: {num_frames} (2 second loop)")
    print(f"FPS: {FPS}")
    print("Animation: Multiple spheres with dual light sources")

    # Create output directory
    os.makedirs("animation_frames", exist_ok=True)

    # Render all frames
    for frame_num in range(num_frames):
        current_time = (frame_num / FPS) % 2.0  # Loop every 2 seconds

        print(f"Rendering frame {frame_num + 1}/{num_frames} (t={current_time:.2f}s)")

        # Render frame
        frame_data = render_frame(current_time)

        # Save frame as binary file
        filename = f"animation_frames/frame_{frame_num:03d}.dat"
        with open(filename, 'wb') as f:
            # Write as unsigned bytes
            f.write(bytes(frame_data))

        # Progress indicator
        if (frame_num + 1) % 10 == 0:
            print(f"  Completed {frame_num + 1} frames...")

    print("\nPre-rendering complete!")
    print(f"Created {num_frames} frame files in 'animation_frames/' directory")
    print(f"Each file is {WIDTH * HEIGHT} bytes")
    print(f"Total size: {(WIDTH * HEIGHT * num_frames) / 1024:.1f} KB")
    print("This creates a seamless 2-second loop with complex scene animation")
    print("\nTo use on Pico:")
    print("1. Copy all .dat files to your Pico's filesystem")
    print("2. Use the Pico playback script to display the animation")
    print("3. Animation will loop continuously")


if __name__ == "__main__":
    main()
