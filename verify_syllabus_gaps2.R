# The R output shown in the blocks that teach_syllabus_gaps2.py adds to lesson rprog-t5. Run: Rscript verify_syllabus_gaps2.R
fails <- function(e) inherits(try(e, silent = TRUE), "try-error")
x <- 7
stopifnot(identical(if (x > 5) "high" else "low", "high"))
grade <- function(m) if (m >= 60) "first" else if (m >= 45) "second" else "fail"
stopifnot(identical(grade(72), "first"), identical(grade(50), "second"), identical(grade(30), "fail"))
stopifnot(is.null(if (x > 10) "big"))
m <- c(72, 50, NA, 30)
stopifnot(identical(ifelse(m >= 45, "pass", "fail"), c("pass", "pass", NA, "fail")))
stopifnot(identical(ifelse(c(-2, 0, 3) > 0, c(-2, 0, 3), 0), c(0, 0, 3)))
stopifnot(fails(if (m >= 45) 1), fails(if (NA) 1), identical(ifelse(TRUE, c(1, 2), 0), 1))
cat("R output: every line holds\n")
