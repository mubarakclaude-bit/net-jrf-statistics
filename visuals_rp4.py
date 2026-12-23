#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t4 (matrices and matrix operators), seed/lesson_rprog_t4.json. Every R output shown is
produced by running the R code; the script asserts the displayed value equals R's. Method: docs/VISUALS.md."""
import sys, subprocess
sys.path.insert(0, "tools")
from visuals_lib import *

RSCRIPT = "C:/Program Files/R/R-4.5.1/bin/Rscript.exe"

def R(code):
    """Run R code; return its printed lines. Every R behaviour shown in a visual comes from here."""
    p = subprocess.run([RSCRIPT, "--vanilla", "-e", code], capture_output=True, text=True, encoding="utf-8")
    assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()

def Rv(expr, pre=""):
    """Evaluate an R expression and return its elements as strings (NA stays 'NA')."""
    if ";" in expr:   # statements before the last one are set-up
        head, expr = expr.rsplit(";", 1)
        pre = (pre + "; " if pre else "") + head
    return R((pre + "; " if pre else "") + "cat(as.character(" + expr + "), sep=intToUtf8(10))")

def C(t, tone=None):
    return {"t": str(t), "tone": tone} if tone else str(t)

VIS = {}

def rows_of(expr, pre="", ncol=None):
    """R matrix -> list of rows (strings), read row by row from R's own t()."""
    nr = int(Rv("nrow(%s)" % expr, pre)[0]); nc = int(Rv("ncol(%s)" % expr, pre)[0])
    flat = Rv("as.vector(t(%s))" % expr, pre)
    return [flat[i * nc:(i + 1) * nc] for i in range(nr)]

# s1 body[0..2]: fill order
down = rows_of("matrix(1:6,nrow=2,ncol=3)")
across = rows_of("matrix(1:6,nrow=2,ncol=3,byrow=TRUE)")
assert down == [["1", "3", "5"], ["2", "4", "6"]] and across == [["1", "2", "3"], ["4", "5", "6"]]
pair = {"1": "ac", "2": "ac", "3": "ok", "4": "ok", "5": "och", "6": "och"}
key = [("ac", "values 1 and 2"), ("ok", "values 3 and 4"), ("och", "values 5 and 6")]
VIS["s1"] = [
 plotgrid("fill-down", "matrix(1:6, 2, 3): the vector fills down the columns",
    "A 2 by 3 matrix with rows 1, 3, 5 and 2, 4, 6. The values 1 and 2 fill column 1, 3 and 4 fill column 2, and 5 and 6 fill column 3.",
    [[C(v, pair[v]) for v in r] for r in down], at=1, rowh=["row 1", "row 2"], colh=["col 1", "col 2", "col 3"], key=key,
    caption="Each column takes the next two values of 1:6, so column 1 is (1, 2), column 2 is (3, 4) and column 3 is (5, 6)."),
 plotgrid("fill-across", "The same vector with byrow = TRUE: filled across the rows",
    "A 2 by 3 matrix with rows 1, 2, 3 and 4, 5, 6. The values 1, 2 and 3 fill row 1 and 4, 5 and 6 fill row 2.",
    [[C(v, pair[v]) for v in r] for r in across], at=2, rowh=["row 1", "row 2"], colh=["col 1", "col 2", "col 3"], key=key,
    caption="Same six values in the same order. With byrow = TRUE each row takes the next three, so the pairs that were columns are now split across rows.")]

# s2 blocks[1]: A[i,], A[,j], A[i,j]
pre = "A <- matrix(1:12,nrow=3,ncol=4)"
A = rows_of("A", pre)
assert Rv("dim(A)", pre) == ["3", "4"]
assert Rv("A[2,]", pre) == ["2", "5", "8", "11"] and Rv("A[,3]", pre) == ["7", "8", "9"] and Rv("A[2,3]", pre) == ["8"]
assert [A[1][j] for j in range(4)] == Rv("A[2,]", pre) and [A[i][2] for i in range(3)] == Rv("A[,3]", pre) and A[1][2] == "8"
cells = [[C(A[i][j], "och" if (i, j) == (1, 2) else "ac" if i == 1 else "ok" if j == 2 else None) for j in range(4)] for i in range(3)]
VIS["s2"] = [plotgrid("matrix-indexing", "Row, column and single-element selection in A",
    "A 3 by 4 matrix with entries 1 to 12 filled down the columns. Row 2 is 2, 5, 8, 11 and is shaded as A[2,]. Column 3 is 7, 8, 9 and is shaded as A[,3]. "
    "Where they cross, the entry 8 is A[2,3].",
    cells, at=1, rowh=["row 1", "row 2", "row 3"], colh=["col 1", "col 2", "col 3", "col 4"],
    key=[("ac", "A[2, ]"), ("ok", "A[ , 3]"), ("och", "A[2, 3]")],
    caption="The index before the comma picks rows and the index after it picks columns. Leave one blank and you get the whole row or column; give both and you get the cell where they meet.")]

# s5 blocks[0], blocks[1]: * versus %*%
pre = "A <- matrix(c(2,1,0,3),2); B <- matrix(c(1,4,2,5),2)"
a = [[int(v) for v in r] for r in rows_of("A", pre)]; b = [[int(v) for v in r] for r in rows_of("B", pre)]
assert a == [[2, 0], [1, 3]] and b == [[1, 2], [4, 5]]
ew = [[int(v) for v in r] for r in rows_of("A*B", pre)]; mp = [[int(v) for v in r] for r in rows_of("A%*%B", pre)]
assert all(ew[i][j] == a[i][j] * b[i][j] for i in range(2) for j in range(2))
assert all(mp[i][j] == sum(a[i][k] * b[k][j] for k in range(2)) for i in range(2) for j in range(2))
assert ew == [[2, 0], [4, 15]] and mp == [[2, 4], [13, 17]]
VIS["s5"] = [
 plotgrid("elementwise", "A * B pairs entries in the same position",
    "A 2 by 2 table for A = [[2, 0], [1, 3]] and B = [[1, 2], [4, 5]]. Each cell of A * B multiplies the two entries in that position: 2 times 1 is 2, 0 times 2 is 0, 1 times 4 is 4, and 3 times 5 is 15.",
    [[C("%d×%d = %d" % (a[i][j], b[i][j], ew[i][j]), "ac") for j in range(2)] for i in range(2)], at=0,
    rowh=["row 1", "row 2"], colh=["col 1", "col 2"],
    caption="Position by position: the entry in row i, column j of A * B uses only the entries in row i, column j of A and of B. The result has the same shape as A and B."),
 plotgrid("matrix-product", "A %*% B combines a row of A with a column of B",
    "A 2 by 2 table for the same A and B. Cell (1,1) is 2 times 1 plus 0 times 4, which is 2. Cell (1,2) is 2 times 2 plus 0 times 5, which is 4. "
    "Cell (2,1) is 1 times 1 plus 3 times 4, which is 13. Cell (2,2) is 1 times 2 plus 3 times 5, which is 17.",
    [[C("%d·%d+%d·%d=%d" % (a[i][0], b[0][j], a[i][1], b[1][j], mp[i][j]), "ok") for j in range(2)] for i in range(2)], at=1,
    rowh=["row 1", "row 2"], colh=["col 1", "col 2"],
    caption="Cell (i, j) is row i of A times column j of B, summed. That is why the inner sizes must match, and it gives 2, 4, 13, 17 here, not the 2, 0, 4, 15 of A * B.")]

# s9 blocks[2]: margins
pre = "M <- matrix(1:4,2,byrow=TRUE)"
m = rows_of("M", pre)
rsum = Rv("rowSums(M)", pre); csum = Rv("colSums(M)", pre); dg = Rv("diag(M)", pre)
assert m == [["1", "2"], ["3", "4"]] and rsum == ["3", "7"] and csum == ["4", "6"] and dg == ["1", "4"]
assert Rv("apply(M,1,sum)", pre) == rsum and Rv("apply(M,2,sum)", pre) == csum
VIS["s9"] = [plotgrid("margin-totals", "rowSums, colSums and diag read straight off the matrix",
    "A 2 by 2 matrix with rows 1, 2 and 3, 4. A column on the right shows rowSums: 3 and 7. A row at the bottom shows colSums: 4 and 6. "
    "The entries 1 and 4 on the diagonal are shaded as diag.",
    [[C(m[0][0], "och"), C(m[0][1]), C(rsum[0], "ac")], [C(m[1][0]), C(m[1][1], "och"), C(rsum[1], "ac")], [C(csum[0], "ok"), C(csum[1], "ok"), ""]],
    at=2, rowh=["row 1", "row 2", "colSums"], colh=["col 1", "col 2", "rowSums"],
    key=[("ac", "rowSums: add across"), ("ok", "colSums: add down"), ("och", "diag")],
    caption="rowSums adds across each row (1 + 2, 3 + 4); colSums adds down each column (1 + 3, 2 + 4); diag takes the entries where row number equals column number.")]

write("seed/lesson_rprog_t4.json", VIS, "1.1",
      "added 6 visuals (fill order down and across, indexing grid, element-wise product, matrix product, margin totals); "
      "every R output shown was run in R and asserted equal to the value displayed.")
