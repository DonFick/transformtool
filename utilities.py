import os
import shutil

def copy_recursive(path_a, path_b):
    # Ensure destination directory exists
    os.makedirs(path_b, exist_ok=True)

    # Walk through all subdirectories and files in path_a
    for root, dirs, files in os.walk(path_a):
        # Determine relative path to maintain directory structure
        rel_path = os.path.relpath(root, path_a)
        dest_dir = os.path.join(path_b, rel_path)

        # Create destination subdirectory if needed
        os.makedirs(dest_dir, exist_ok=True)

        # Copy each file
        for file in files:
            src_file = os.path.join(root, file)
            dest_file = os.path.join(dest_dir, file)
            shutil.copy2(src_file, dest_file)  # preserves metadata

# Example usage:
# copy_recursive("/path/to/source", "/path/to/destination")
