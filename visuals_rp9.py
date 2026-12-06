#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t9 (LaTeX and word processing), seed/lesson_rprog_t9.json. Every LaTeX snippet shown is
compiled with pdflatex before it is drawn. Method: docs/VISUALS.md."""
import os, shutil, subprocess, sys, tempfile
sys.path.insert(0, "tools")
from visuals_lib import *

def compiles(tex, runs=1):
    """Compile a document with pdflatex; True when it builds without error."""
    d = tempfile.mkdtemp()
    try:
        with open(os.path.join(d, "t.tex"), "w", encoding="utf-8") as f:
            f.write(tex)
        for _ in range(runs):
            p = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "t.tex"], cwd=d, capture_output=True, text=True)
            if p.returncode != 0:
                return False
        return os.path.exists(os.path.join(d, "t.pdf"))
    finally:
        shutil.rmtree(d, ignore_errors=True)

VIS = {}

# s1 body[0], body[1]: the skeleton
skeleton = "\\documentclass{article}\n\\usepackage{amsmath}\n\\begin{document}\nThe sample mean $\\bar{x}$ is 5.\n\\end{document}\n"
assert compiles(skeleton)
VIS["s1"] = [anatomy("skeleton", "The skeleton of a minimal LaTeX file",
    "A minimal LaTeX file in five parts. The first line, documentclass article, declares the class. The second, usepackage amsmath, loads a package. "
    "Together these two lines are the preamble. Then begin document opens the body, a line of content follows, and end document closes it.",
    [("\\documentclass{article}", "declares the class: the overall layout", "ac"),
     ("\\usepackage{amsmath}", "preamble: packages and settings", "ac"),
     ("\\begin{document}", "the body opens here", "ok"),
     ("The sample mean $\\bar{x}$ is 5.", "content: what the reader sees", "och"),
     ("\\end{document}", "the body closes here", "ok")], at=1,
    caption="Everything above begin{document} is the preamble and prints nothing. Only the part between begin and end appears in the PDF.")]

# s2 blocks[0], blocks[1]: a command, then an environment
assert compiles("\\documentclass{article}\n\\begin{document}\nThe \\textbf{results} are shown.\n\\end{document}\n")
env = "\\documentclass{article}\n\\begin{document}\n\\begin{itemize}\n\\item first\n\\item second\n\\end{itemize}\n\\end{document}\n"
assert compiles(env)
VIS["s2"] = [
 anatomy("command-anatomy", "A command: a backslash, a name, and its argument",
    "The command textbf with its argument. The backslash and name mark a command, and the braces hold the text it acts on, here the word results.",
    [("The ", None, None), ("\\textbf", "command: a backslash, then the name", "ac"), ("{results}", "argument: the text it acts on", "ok"), (" are shown.", None, None)], at=0,
    caption="The backslash tells LaTeX that what follows is an instruction, not text. The braces mark exactly what the instruction applies to."),
 anatomy("environment-anatomy", "An environment: opened and closed under the same name",
    "An itemize environment. It opens with begin itemize, holds two item lines, and closes with end itemize, using the same name both times.",
    [("\\begin{itemize}", "opens the environment, named itemize", "ac"), ("\\item first", "content inside", "och"), ("\\item second", "content inside", "och"),
     ("\\end{itemize}", "closes it, with the same name", "ac")], at=1,
    caption="Every begin needs a matching end with the same name. The document itself is an environment, which is why the skeleton ends with end{document}.")]

# s5 blocks[0], blocks[1]: inline versus displayed
inline = "The mean $\\bar{x}$ is 5."
disp = "The mean is\n\\[ \\bar{x} = \\frac{1}{n}\\sum_{i=1}^{n} x_i \\]"
assert compiles("\\documentclass{article}\n\\usepackage{amsmath}\n\\begin{document}\n" + inline + "\n\n" + disp + "\n\\end{document}\n")
VIS["s5"] = [compare("inline-vs-display", "Inline and displayed mathematics",
    "Two columns. Inline mathematics sits between dollar signs inside a sentence. Displayed mathematics sits between backslash-bracket delimiters and appears on its own centred line.",
    [("Inline", "ac", ["Between dollar signs: $...$", "Stays on the line of the sentence", "The mean $\\bar{x}$ is 5."]),
     ("Displayed", "och", ["Between \\[ and \\]", "Gets a line of its own, centred", "\\[ \\bar{x} = \\frac{1}{n}\\sum_{i=1}^{n} x_i \\]"])],
    at=1, caption="Use inline for a symbol inside a sentence, displayed for a standalone equation.")]

# s7 blocks[0], blocks[1]: the same job in each tool
toc = "\\documentclass{article}\n\\begin{document}\n\\tableofcontents\n\\section{Method}\nText.\n\\subsection{Data}\nText.\n\\end{document}\n"
assert compiles(toc, runs=2)
VIS["s7"] = [compare("latex-vs-word", "The same document jobs in LaTeX and in a word processor",
    "Two columns comparing how each tool handles headings, a table of contents, and what you edit. In LaTeX you type section commands, call tableofcontents, and edit a source file that you compile. "
    "In a word processor you apply Heading styles, insert a contents field, and edit the page directly.",
    [("LaTeX", "ac", ["Headings: \\section, \\subsection", "Contents: \\tableofcontents, rebuilt when you compile", "You edit: a .tex source file, then compile to PDF"]),
     ("Word processor", "ok", ["Headings: Heading 1, Heading 2 styles", "Contents: an inserted field built from those styles, updated on request", "You edit: the formatted page itself"])],
    at=1, caption="In both tools the contents list is generated from the heading structure, not typed by hand. The difference is whether you mark the structure in source text or with styles.")]

write("seed/lesson_rprog_t9.json", VIS, "1.2",
      "added 5 visuals (document skeleton, command and environment anatomies, inline versus displayed math, LaTeX versus word processor); "
      "every LaTeX snippet shown was compiled with pdflatex before it was drawn.")
