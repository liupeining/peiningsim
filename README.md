# PeiningSim

The first part of my own electromagnetic simulation software: a desktop app that turns a 2D drawing into a mesh that a solver can work on. I wrote it in Python with PyQt5 in spring 2023.

![Two rectangles and a triangle, split into a mesh](docs/screenshot.png)

## The idea

Programs that simulate electric and magnetic fields usually work in four steps. I wanted to build all of them myself, and started from the beginning:

| Step | What happens | Status |
|---|---|:---:|
| 1. Geometry | Draw the shapes, such as a wire or an iron core | Done |
| 2. Materials | Say what each shape is made of, because copper and iron affect a field differently | Done for rectangles |
| 3. Mesh | Split the shapes into small triangles and save them as XML | Done |
| 4. Solver | Calculate the field on every triangle, then show the result | **Not built** |

The mesh matters because of how the finite element method works. The field equations are too hard to solve exactly for most shapes. On a tiny triangle, a simple approximation is enough. Smaller triangles give a more accurate result and take longer to calculate.

I planned to write step 4 with [FEniCS](https://fenicsproject.org/), a library for finite element simulations. The **Solve** button only reads an exported file and reports its size.

**I'm not planning to continue this project for now.** The first three steps work as described here.

## Run it

Tested with Python 3.11 on macOS.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python PeiningSimV1.0/main.py
```

On Windows, activate with `.venv\Scripts\activate` instead.

## Try it in one minute

![Animation: two rectangles are drawn, set to iron and copper, split into a mesh, and exported](docs/usage.gif)

The recording uses two shapes. To start with one:

1. Enter `0`, `0`, `4`, `2` in the four boxes and click **Rectangle**.
2. Select the rectangle in the list, click **Add Material**, and enter `copper`.
3. Click **Triangulate** and enter `0.1` as the largest triangle area. A smaller number gives a finer mesh.
4. Click **Export XML** to save the mesh.

## What each button does

| Button | What it does |
|---|---|
| Rectangle | Draws a rectangle from X, Y, width and height |
| Line | Draws a line from its start point to its end point. Lines that form a closed loop are listed as a polygon |
| Delete | Deletes the selected shape. Deleting a polygon also deletes its lines |
| Change | Applies the numbers in the boxes to the selected rectangle |
| Triangulate | Splits all closed shapes into triangles |
| Add Material | Assigns a material name to the selected rectangle |
| Export XML | Saves the mesh |
| Solve | Reads an exported file. Solving is not implemented |

Double-click a shape in the list to highlight it and load its numbers into the boxes. Changing any shape removes the mesh, so click **Triangulate** again before you export.

## Exported file

```xml
<Mesh>
  <Vertices>   <Vertex><X>0.0</X><Y>0.0</Y><Material>copper</Material></Vertex> ... </Vertices>
  <Segments>   <Segment><Start>0</Start><End>1</End></Segment> ...                  </Segments>
  <Triangles>  <Triangle><Vertex1>..</Vertex1><Vertex2>..</Vertex2><Vertex3>..</Vertex3></Triangle> ... </Triangles>
</Mesh>
```

Segments and triangles refer to vertices by their position in the list, starting at 0. A vertex without a material has the value `None`.

## Code overview

Everything is in `PeiningSimV1.0/`.

| File | Role |
|---|---|
| `main.py` | Starts the app |
| `drawer.py` | Main window and what each button does |
| `drawerInit.py` | Layout: canvas, boxes, buttons and list |
| `closedShape.py` | Detects when lines form a closed shape |
| `meshTriangulate.py` | Builds the mesh with the `triangle` library and draws it |
| `addMaterialDialog.py` | Asks for a material and assigns it to vertices |
| `xmlExport.py`, `xmlSolver.py` | Write and read the mesh file |

## Known limits

- Materials can be assigned to rectangles, not to polygons or lines.
- Materials are stored per vertex. Where two shapes touch, the shared vertices take the material added last. A real solver would need materials per triangle.
- **Change** works on rectangles only. To change a line, delete it and draw it again.
- There is no undo, and drawings cannot be saved, only exported as a mesh.

## Tests

```sh
pip install pytest
python -m pytest
```
