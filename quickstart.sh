#!/bin/bash

# Cosmic Unicorn Ray Marching - Quick Start Script

echo "🌟 Cosmic Unicorn Ray Marching Renderer"
echo "========================================"
echo ""

# Check if pygame is installed
if ! python -c "import pygame" 2>/dev/null; then
    echo "📦 Installing pygame..."
    pip install -r requirements.txt
fi

# Check arguments
if [ "$1" == "preview" ]; then
    echo "🎥 Starting preview mode..."
    python render_pc.py --mode preview
elif [ "$1" == "render" ]; then
    FRAMES=${2:-60}
    echo "🎬 Rendering $FRAMES frames..."
    python render_pc.py --mode render --frames $FRAMES
    echo ""
    echo "✅ Rendering complete!"
    echo "📁 Files saved in animation_frames/ directory"
    echo ""
    echo "Next steps:"
    echo "1. Connect your Pico W with Cosmic Unicorn"
    echo "2. Open Thonny IDE"
    echo "3. Upload all .dat files to Pico root directory"
    echo "4. Upload player_pico.py as main.py"
    echo "5. Reset Pico to start animation"
else
    echo "Usage:"
    echo "  ./quickstart.sh preview          # Real-time preview"
    echo "  ./quickstart.sh render [frames]  # Render frames (default: 60)"
    echo ""
    echo "Examples:"
    echo "  ./quickstart.sh preview"
    echo "  ./quickstart.sh render"
    echo "  ./quickstart.sh render 120"
fi
