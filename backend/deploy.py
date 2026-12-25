
import os
import shutil
import zipfile
import subprocess
import stat
import time


def handle_remove_readonly(func, path, exc_info):
    """
    Handle Windows permission errors when deleting Docker-created files.
    """
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except Exception as error:
        print(f"Could not remove {path}: {error}")
        raise


def clean_directory(path):
    """
    Remove a directory safely, including read-only files.
    """
    if os.path.exists(path):
        print(f"Cleaning {path}...")

        for attempt in range(3):
            try:
                shutil.rmtree(
                    path,
                    onerror=handle_remove_readonly
                )
                break

            except PermissionError:
                if attempt == 2:
                    raise

                print("Permission issue. Retrying cleanup...")
                time.sleep(1)


def main():

    # Always run from the backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    print("Creating Lambda deployment package...")

    # Clean old package and ZIP
    clean_directory("lambda-package")

    if os.path.exists("lambda-deployment.zip"):
        os.remove("lambda-deployment.zip")

    # Create fresh package directory
    os.makedirs("lambda-package")

    # Install dependencies using Docker with Lambda runtime image
    print("Installing dependencies for Lambda runtime...")

    subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "-v",
            f"{os.getcwd()}:/var/task",
            "--platform",
            "linux/amd64",
            "--entrypoint",
            "",
            "public.ecr.aws/lambda/python:3.12",
            "/bin/sh",
            "-c",
            "pip install --target /var/task/lambda-package "
            "-r /var/task/requirements.txt "
            "--platform manylinux2014_x86_64 "
            "--only-binary=:all: --upgrade",
        ],
        check=True,
    )

    # Copy application files
    print("Copying application files...")

    for file in [
        "server.py",
        "lambda_handler.py",
        "context.py",
        "resources.py"
    ]:

        if os.path.exists(file):
            shutil.copy2(file, "lambda-package/")

    # Copy data directory if it exists
    if os.path.exists("data"):

        clean_directory("lambda-package/data")

        shutil.copytree(
            "data",
            "lambda-package/data"
        )

    # Create ZIP from the newly built package
    print("Creating ZIP file...")

    with zipfile.ZipFile(
        "lambda-deployment.zip",
        "w",
        zipfile.ZIP_DEFLATED
    ) as zipf:

        for root, dirs, files in os.walk("lambda-package"):

            for file in files:

                file_path = os.path.join(root, file)

                arcname = os.path.relpath(
                    file_path,
                    "lambda-package"
                )

                zipf.write(
                    file_path,
                    arcname
                )

    # Show package size
    size_mb = os.path.getsize("lambda-deployment.zip") / (1024 * 1024)

    print(f"✓ Created lambda-deployment.zip ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
