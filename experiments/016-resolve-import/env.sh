# Same workaround as UVA's activate.sh: this macOS setup needs expat from
# Homebrew and the platform patch, or pip fails.
source .venv/bin/activate
export DYLD_LIBRARY_PATH="/opt/homebrew/opt/expat/lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
export PYTHONPATH="$PWD/../../universal-video-analyzer/.venv/patches${PYTHONPATH:+:$PYTHONPATH}"
