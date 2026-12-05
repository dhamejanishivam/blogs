"""Build the Hugo site and publish the generated files to GitHub Pages.

GitHub Pages serves this repository's root, so the generated output in
public/ is copied over the root HTML after every build.
"""
import os
import shutil
import subprocess
import sys

blog_path = os.path.dirname(os.path.abspath(__file__))
public_path = os.path.join(blog_path, "public")
hugo = os.environ.get("HUGO", "hugo")
message = sys.argv[1] if len(sys.argv) > 1 else "pushed_via_python"

subprocess.run([hugo], cwd=blog_path, check=True)
shutil.copytree(public_path, blog_path, dirs_exist_ok=True)

subprocess.run(["git", "add", "."], cwd=blog_path, check=True)
subprocess.run(["git", "commit", "-m", message], cwd=blog_path, check=True)
subprocess.run(["git", "push"], cwd=blog_path, check=True)
