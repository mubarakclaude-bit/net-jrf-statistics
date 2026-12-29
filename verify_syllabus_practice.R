# The R outputs printed in rprog_syllabus_practice.json, and the BIBD and time series figures of the same batch. Run: Rscript verify_syllabus_practice.R
x <- seq(2, 14, by = 3); stopifnot(sum(x) == 40, length(x) == 5)
stopifnot(identical(rep(c(3, 1), times = c(2, 3)), c(3, 3, 1, 1, 1)), identical(rep(c(3, 1), times = 3), c(3, 1, 3, 1, 3, 1)), identical(rep(c(3, 1), each = 3), c(3, 3, 3, 1, 1, 1)))
n <- 5; stopifnot(prod(1:n-1) == 0, prod(1:(n-1)) == 24, prod(1:n) == 120)
stopifnot(all.equal(seq(0, 1, length.out = 6)[3], 0.4))
s <- "Variance"; stopifnot(length(s) == 1, nchar(s) == 8)
stopifnot(paste0("T", 1:3, collapse = "-") == "T1-T2-T3", identical(paste("T", 1:3, sep = "-"), c("T-1", "T-2", "T-3")))
x <- c("25", "9", "100"); stopifnot(identical(sort(x), c("100", "25", "9")), identical(sort(as.numeric(x)), c(9, 25, 100)))
stopifnot(substr("Regression", 3, 5) == "gre", substr("Regression", 3, 7) == "gress", substr("Regression", 4, 6) == "res", substr("Regression", 2, 4) == "egr")
# inter-block: least squares on the block totals of a real BIBD, with the covariance worked out from the model
est <- function(N, r, lam, s2, sb2) { k <- sum(N[, 1]); v <- nrow(N); b <- ncol(N)
  A <- (N - r / b) / (r - lam)                        # tau_i = sum over blocks of A[i, j] * total_j
  stopifnot(all.equal(A %*% t(N), diag(v) - 1 / v))   # unbiased for tau when the effects add to 0
  d <- A[1, ] - A[2, ]; sum(d^2) * k * (s2 + k * sb2) }
N4 <- apply(combn(4, 2), 2, function(z) as.numeric(1:4 %in% z)); stopifnot(all.equal(est(N4, 3, 1, 4, 1), 12))
N7 <- sapply(0:6, function(j) as.numeric(1:7 %in% ((c(0, 1, 3) + j) %% 7 + 1))); stopifnot(all.equal(est(N7, 3, 1, 1, 0), 2 * 3 / 2), (150 - 3 * 336 / 7) / 2 == 3)
w <- c(1/4, 1/12); w <- w / sum(w); stopifnot(all.equal(sum(w^2 * c(4, 12)), 3))
y <- c(2, 1, 2, 1); stopifnot(all.equal(unname(coef(lm(y[-1] ~ 0 + y[-4]))), 2/3))
a <- 200 * log(c(2, 1.8, 1.79)) + 2 * 1:3; stopifnot(which.min(a) == 2, all.equal(round(a, 2), c(140.63, 121.56, 122.44)))
cat("16 practice questions: every R output and figure confirmed\n")
