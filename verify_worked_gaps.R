# The R answers in teach_worked_gaps.py. Run: Rscript verify_worked_gaps.R
stopifnot(17 %/% 5 == 3, 17 %% 5 == 2, identical(c(1, 2, 3, 4, 5, 6) * c(1, 10), c(1, 20, 3, 40, 5, 60)), identical(seq(3, 15, by = 4), c(3, 7, 11, 15)),
  identical(rep(c("a", "b"), each = 2, times = 2), c("a", "a", "b", "b", "a", "a", "b", "b")), nchar("Sampling") == 8, substr("Sampling", 1, 4) == "Samp",
  identical(paste0("Q", seq(2, 6, by = 2)), c("Q2", "Q4", "Q6")))
A <- matrix(c(2, 1, 1, 3), nrow = 2); b <- c(5, 10)
stopifnot(all.equal(det(A), 5), all.equal(solve(A, b), c(1, 3)), all.equal(solve(A), matrix(c(.6, -.2, -.2, .4), 2)), all.equal(A %*% solve(A), diag(2)), identical(A * A, matrix(c(4, 1, 1, 9), 2)), identical(A %*% A, matrix(c(5, 5, 5, 10), 2)))
d <- tempfile(); dir.create(d); f <- file.path(d, "tools.R"); writeLines(c("cv <- function(x) sd(x) / mean(x)", "cv(c(4, 6, 8))"), f)
stopifnot(inherits(try(cv(c(4, 6, 8)), silent = TRUE), "try-error"))
shown <- capture.output(source(f)); stopifnot(length(shown) == 0, all.equal(round(cv(c(4, 6, 8)), 3), .333))
g <- file.path(d, "main.R"); writeLines("1 + 1", g); stopifnot(any(grepl("[1] 2", system2(file.path(R.home("bin"), "Rscript"), shQuote(g), stdout = TRUE), fixed = TRUE)))
cat("worked gaps: every R line holds\n")
