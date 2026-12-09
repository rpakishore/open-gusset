"""Skip tests whose external tools are missing, instead of failing them.

Gmsh's Python wheel loads system GL/X libraries. On Linux without a desktop they are often absent,
and `import gmsh` raises OSError (for example "libGLU.so.1: cannot open shared object file").
"""

import os
import shutil

import pytest

GMSH_LIBS = "libglu1-mesa libxcursor1 libxft2 libxinerama1"


@pytest.fixture
def need_gmsh():
    try:
        import gmsh  # noqa: F401
    except (ImportError, OSError) as e:
        pytest.skip(f"Gmsh cannot be imported ({e}); on Linux without a desktop, apt install {GMSH_LIBS}")


@pytest.fixture
def need_ccx():
    if shutil.which(os.environ.get("CCX", "ccx")) is None:
        pytest.skip("CalculiX (ccx) not installed")
