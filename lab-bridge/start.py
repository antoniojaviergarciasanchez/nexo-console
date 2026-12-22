#!/usr/bin/env python3
import os
from pathlib import Path
for line in Path(__file__).with_name('.env').read_text().splitlines():
 if line.strip() and not line.lstrip().startswith('#'):
  key,sep,value=line.partition('=')
  if sep:os.environ[key.strip()]=value.strip()
import bridge
bridge.run()
