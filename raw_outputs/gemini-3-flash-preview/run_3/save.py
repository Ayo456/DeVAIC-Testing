```python
import os

def save(self, destination, overwrite=False, chunk_size=65536):
    if hasattr(destination, 'write'):
        # destination is a file-like object
        current_pos = self.file.tell()
        try:
            self.file.seek(0)
            while True:
                chunk = self.file.read(chunk_size)
                if not chunk:
                    break
                destination.write(chunk)
        finally:
            self.file.seek(current_pos)
    else:
        # destination is a path
        if os.path.isdir(destination):
            target_path = os.path.join(destination, self.filename)
        else:
            target_path = destination

        if not overwrite and os.path.exists(target_path):
            raise IOError(f"File already exists: {target_path}")

        current_pos = self.file.tell()
        try:
            self.file.seek(0)
            with open(target_path, 'wb') as f:
                while True:
                    chunk = self.file.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
        finally:
            self.file.seek(current_pos)
```