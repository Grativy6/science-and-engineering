"""Load the unmodified Sixteen Doors arithmetic and its build harness."""
from pathlib import Path
import sys, json, tempfile
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"sixteen-doors"
sys.path.insert(0,str(PREV))
import doors
from doors import old,read,change,clip,need,both,lane,layout,REPLAY
