```python
import os

def save(self, destination, overwrite=False, chunk_size=65536):
    original_pos = self.file.tell()
    self.file.seek(0)

    try:
        if hasattr(destination, 'write'):
            # It's a file-like object
            while True:
                chunk = self.file.read(chunk_size)
                if not chunk:
                    break
                destination.write(chunk)
        else:
            # It's a path
            target_path = destination
            if os.path.isdir(target_path):
                target_path = os.path.join(target_path, self.filename)
            
            if not overwrite and os.path.exists(target_path):
                raise IOError(f"File '{target_path}' already exists.")
            
            with open(target_path, 'wb') as f:
                while True:
                    chunk = self.file.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
    finally:
        self.file.seek(original_pos)
```