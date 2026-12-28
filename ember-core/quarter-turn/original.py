"""Reference to the unchanged two-edge build and Pocket Guide layout."""
from pathlib import Path
import json,sys,tempfile
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"both-edges"
sys.path.insert(0,str(PREV))
import edges,guide
from edges import old,read,need,change,layout,words,REPLAY,EDGES,lane
from guide import both
