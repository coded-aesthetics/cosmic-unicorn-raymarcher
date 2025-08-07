import time
import os
from cosmic import CosmicUnicorn
from picographics import PicoGraphics, DISPLAY_COSMIC_UNICORN

# Initialize Cosmic Unicorn
cosmic = CosmicUnicorn()
graphics = PicoGraphics(DISPLAY_COSMIC_UNICORN)

# Display dimensions
WIDTH, HEIGHT = graphics.get_bounds()
FRAME_SIZE = WIDTH * HEIGHT  # 1024 bytes per frame

# Animation settings
FRAME_DELAY = 0.033  # ~30 FPS (33ms between frames)
LOOP_ANIMATION = True

# Color configuration - change these to customize the color gradient
# COLOR_1 = (0, 0, 128)      # Dark blue (low brightness)
# COLOR_2 = (255, 255, 255)  # White (high brightness)

# Alternative color schemes - uncomment to use:
COLOR_1 = (0, 0, 0)      # Black to cyan
COLOR_2 = (0, 255, 255)  

# COLOR_1 = (128, 0, 128)    # Purple to yellow
# COLOR_2 = (255, 255, 0)
# 
# COLOR_1 = (255, 0, 0)      # Red to cyan
# COLOR_2 = (0, 255, 255)
#
# COLOR_1 = (0, 0, 0)        # Black to orange
# COLOR_2 = (255, 165, 0)

# Pre-computed color lookup table for performance
COLOR_LOOKUP = []

def init_color_lookup():
    """Pre-compute all possible gradient colors for fast lookup"""
    global COLOR_LOOKUP
    COLOR_LOOKUP = []
    
    r1, g1, b1 = COLOR_1
    r2, g2, b2 = COLOR_2
    
    # Pre-calculate all 256 possible colors
    for brightness in range(256):
        ratio = brightness / 255.0
        
        # Linear interpolation for each channel
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        
        # Clamp values to valid range
        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))
        
        COLOR_LOOKUP.append((r, g, b))

def load_frame(frame_number):
    """Load a single frame from file and return pre-computed color data"""
    filename = f"frame_{frame_number:03d}.dat"
    
    try:
        with open(filename, 'rb') as f:
            brightness_data = f.read(FRAME_SIZE)
            if len(brightness_data) != FRAME_SIZE:
                print(f"Warning: Frame {frame_number} has incorrect size")
                return None
            
            # Convert brightness values to colors using lookup table
            color_data = []
            for brightness in brightness_data:
                color_data.append(COLOR_LOOKUP[brightness])
            
            return color_data
    except OSError:
        print(f"Could not load frame {frame_number}")
        return None

def display_frame(frame_data):
    """Display frame data on the Cosmic Unicorn with pre-computed colors"""
    if frame_data is None:
        return
    
    # Clear the graphics buffer
    graphics.set_pen(graphics.create_pen(0, 0, 0))
    graphics.clear()
    
    # Set each pixel using pre-computed colors
    for i, (r, g, b) in enumerate(frame_data):
        x = i % WIDTH
        y = i // WIDTH
        
        if y < HEIGHT:  # Safety check
            color = graphics.create_pen(r, g, b)
            graphics.set_pen(color)
            graphics.pixel(x, y)
    
    # Update the display
    cosmic.update(graphics)

def count_available_frames():
    """Count how many frame files are available"""
    frame_count = 0
    while True:
        filename = f"frame_{frame_count:03d}.dat"
        try:
            with open(filename, 'rb'):
                frame_count += 1
        except OSError:
            break
    return frame_count

def play_animation():
    """Main animation playback loop"""
    # Count available frames
    total_frames = count_available_frames()
    print(f"Found {total_frames} animation frames")
    
    if total_frames == 0:
        print("No animation frames found!")
        print("Make sure .dat files are copied to the Pico")
        return
    
    print("Starting animation playback...")
    print("Use brightness up/down buttons to adjust LED brightness")
    print("Press any other button to pause/resume")
    
    frame_number = 0
    paused = False
    last_frame_time = time.ticks_ms()
    
    while True:
        current_time = time.ticks_ms()
        
        # Check buttons
        if cosmic.is_pressed(CosmicUnicorn.SWITCH_BRIGHTNESS_UP):
            cosmic.adjust_brightness(+0.1)
            time.sleep(0.1)  # Debounce
        
        if cosmic.is_pressed(CosmicUnicorn.SWITCH_BRIGHTNESS_DOWN):
            cosmic.adjust_brightness(-0.1)
            time.sleep(0.1)  # Debounce
        
        # Check for pause/resume (any other button)
        if (cosmic.is_pressed(CosmicUnicorn.SWITCH_A) or 
            cosmic.is_pressed(CosmicUnicorn.SWITCH_B) or 
            cosmic.is_pressed(CosmicUnicorn.SWITCH_C) or 
            cosmic.is_pressed(CosmicUnicorn.SWITCH_D)):
            paused = not paused
            print("Paused" if paused else "Resumed")
            time.sleep(0.3)  # Debounce
        
        # Animation timing
        if not paused and (current_time - last_frame_time) >= (FRAME_DELAY * 1000):
            # Load and display current frame
            frame_data = load_frame(frame_number)
            display_frame(frame_data)
            
            # Advance to next frame
            frame_number += 1
            if frame_number >= total_frames:
                if LOOP_ANIMATION:
                    frame_number = 0
                    print("Animation loop complete, restarting...")
                else:
                    print("Animation complete")
                    break
            
            last_frame_time = current_time
        
        # Small delay to prevent busy waiting
        time.sleep(0.001)

def test_single_frame():
    """Test function to display just the first frame"""
    print("Testing first frame...")
    frame_data = load_frame(0)
    if frame_data:
        display_frame(frame_data)
        print("First frame displayed successfully")
    else:
        print("Could not load first frame")

def main():
    print("Cosmic Unicorn Animation Player")
    print("================================")
    print(f"Color gradient: {COLOR_1} → {COLOR_2}")
    
    # Initialize color lookup table for fast performance
    print("Initializing color lookup table...")
    init_color_lookup()
    
    # Set initial brightness
    cosmic.set_brightness(0.5)
    
    try:
        # Start animation playback
        play_animation()
    except KeyboardInterrupt:
        print("\nAnimation stopped by user")
    except Exception as e:
        print(f"Error during playback: {e}")
        # Try to display first frame as fallback
        test_single_frame()

if __name__ == "__main__":
    main()
