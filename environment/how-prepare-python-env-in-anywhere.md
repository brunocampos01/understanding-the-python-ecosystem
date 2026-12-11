# How to Prepare a Python Environment Anywhere
1. [Local](#running-in-local)
2. [Development: Virtual Environment](#running-in-virtual-environment)
3. [Deploy: Container](#running-in-container)

## Running in Local
Install Python dependencies, test the Python environment, and delete all compiled Python files.

Run these commands from the project's root directory (`-C environment` tells `make` where the makefile is).

```shell script
make -C environment help

# Available rules:

# clean                       Delete all compiled Python files
# install_dependencies        Install Python Dependencies
# test_environment            Test that the Python environment is set up correctly
```

```shell script
make -C environment install_dependencies
make -C environment test_environment
make -C environment clean
```

---

## Running in Virtual Environment
1. Create virtual environment
```shell script
python3 -m venv venv
```

2. Activate this semi-isolated environment
```shell script
source venv/bin/activate
```

3. Install the libraries (if the project has a `requirements.txt`)
```shell script
pip install -r requirements.txt
```

To create a `requirements.txt` from a folder of notebooks, use [create_requirements_from_notebook.sh](create_requirements_from_notebook.sh):
```shell script
./environment/create_requirements_from_notebook.sh <NOTEBOOKS_DIR>
```

---

## Running in Container
You must be in the project's root directory. The image runs Jupyter Notebook on port 8888.
On Linux, add `sudo` before `docker` if your user is not in the `docker` group.
```sh
name_project=$(basename "$(pwd)")
echo "$name_project"
docker build --no-cache -t "$name_project" -f environment/container/Dockerfile .
docker run -it -p 8888:8888 "$name_project"
```

Open the `http://127.0.0.1:8888/?token=...` link printed in the terminal.
