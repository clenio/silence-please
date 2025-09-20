# Silence Please - CLI White Noise Player

Super simple CLI app to play white noise and rain sounds (or any other audio file) for concentration in background.

### Features:
- **🎲 Random playback**: By default chooses a random sound
- **📁 Fixed sounds**: Uses .mp3 files from local folder  
- **🔁 Loop playback**: By default repeats infinitely
- **🔍 Auto-discovery**: Automatically lists files from folder
- **⚡ Background by default**: Terminal stays free after starting sound


## Installation

### From source:
```bash
# Install dependencies
pip install -r requirements.txt

# Give execution permissions
chmod +x silence-please.py
chmod +x install.py

# Run complete installation
# - Copies audio files to ~/.silence-please/audio/
# - Installs 'silence-please' command to PATH (~/.local/bin/)
./install.py

# If needed, add ~/.local/bin to PATH (script will show instructions)
```

### Manual installation:
```bash
# Install dependencies
pip install -r requirements.txt

# Give execution permission
chmod +x silence-please.py

# Create folder and copy files manually
mkdir -p ~/.silence-please/audio/
cp audio/*.mp3 ~/.silence-please/audio/
```

## Usage

### Basic commands:

```bash
# Play randomly (background by default)
silence-please play

# Play specific sound
silence-please play rain            # Plays rain.mp3
silence-please play white-noise     # Plays white-noise.mp3
silence-please play storm           # Plays storm.mp3

# Controls (work from any terminal!)
silence-please toggle               # Toggle: starts if stopped, stops if playing
silence-please stop                 # Stops background playback
silence-please kill-all             # Forces termination of all processes
silence-please status               # Shows what's playing
silence-please list                 # Lists available sounds

# Advanced options
silence-please play NAME --no-loop  # Plays without repeating
silence-please play -b              # Force background (default)
```

**Note**: If you didn't run `./install.py`, use `./silence-please.py` instead of `silence-please`

### How to add sounds:

1. Download .mp3 files from any source (Pixabay, Freesound, etc.)
2. Save to folder: `~/.silence-please/audio/`
3. Rename with descriptive names (e.g. `light-rain.mp3`, `white-noise.mp3`)
4. Use: `silence-please list` to see available sounds  
5. Play with: `silence-please play filename`

### File location:

Audio files are stored in `~/.silence-please/audio/`

## Playback control:

- `silence-please toggle`: Toggles between play and stop (if stopped, starts; if playing, stops)
- `silence-please toggle NAME`: Toggle with specific sound
- `silence-please stop`: Stops any background playback
- `silence-please kill-all`: Forces termination of all processes (cleans orphans)
- `silence-please status`: Shows current sound, time and PID
- **Multi-terminal**: Commands work from any terminal
- **Auto-stop**: New sound automatically stops the previous one
- **Smart toggle**: Resumes last played sound or chooses random
- **Guaranteed cleanup**: Toggle always kills all processes before deciding action