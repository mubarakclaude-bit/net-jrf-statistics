# Every figure in the practice on Midzuno, McNemar, Cp, ANCOVA and MANOVA, checked by listing samples or by R's own functions. Run: Rscript verify_syllabus_practice2.R
eq <- function(a, b, t = 1e-8) stopifnot(all.equal(as.numeric(a), as.numeric(b), tolerance = t))
midz <- function(x, n) { N <- length(x); S <- combn(N, n); list(S = S, P = apply(S, 2, function(s) sum(x[s]) / sum(x) / choose(N - 1, n - 1))) }
m <- midz(1:4, 2); eq(sum(m$P), 1); eq(m$P[which(m$S[1, ] == 3 & m$S[2, ] == 4)], 7/30); eq(3.5 / (2.5 * 6), 7/30)
x <- c(5, rep(15/9, 9)); m <- midz(x, 4); eq(sum(m$P[colSums(m$S == 1) == 1]), 0.5)
set.seed(1); x <- runif(7, 1, 9); y <- rnorm(7, 5, 3); m <- midz(x, 3); r <- apply(m$S, 2, function(s) sum(x) * sum(y[s]) / sum(x[s])); eq(sum(m$P * r), sum(y))
stopifnot(abs(mean(r) - sum(y)) > 1e-3)                                    # simple random sampling: biased
tab <- matrix(c(40, 10, 25, 25), 2)                                        # rows before, columns after
eq(mcnemar.test(tab, correct = FALSE)$statistic, 225/35); eq(mcnemar.test(tab)$statistic, 5.6); eq(round(225/35, 2), 6.43)
eq(round(binom.test(1, 8)$p.value, 4), 0.0703); eq(round(pbinom(1, 8, .5), 4), 0.0352)
# Cp: the full model gives p, and Cp equals SSE/s2 - n + 2p from real fits
d <- data.frame(matrix(rnorm(40 * 5), 40)); d$y <- d$X1 + 2 * d$X2 + rnorm(40); f <- lm(y ~ ., d); s2 <- summary(f)$sigma^2
cp <- function(g) deviance(g) / s2 - 40 + 2 * length(coef(g)); eq(cp(f), 6); stopifnot(cp(lm(y ~ X1, d)) > 10)
eq(c(70, 44, 43, 40) / 2 - 25 + 2 * 2:5, c(14, 3, 4.5, 5)); eq(120/4 - 30 + 8, 8)
# ANCOVA: error line, degrees of freedom and adjusted mean against lm
g <- gl(4, 6); x <- rnorm(24, 6) + as.numeric(g); y <- 3 + as.numeric(g) + 1.5 * x + rnorm(24); f <- lm(y ~ g + x); stopifnot(f$df.residual == 19)
e <- function(a, b) sum(resid(lm(a ~ g)) * resid(lm(b ~ g))); eq(deviance(f), e(y, y) - e(x, y)^2 / e(x, x)); eq(coef(f)["x"], e(x, y) / e(x, x))
eq(predict(f, data.frame(g = "1", x = mean(x))), mean(y[g == 1]) - coef(f)["x"] * (mean(x[g == 1]) - mean(x))); eq(20 - 1.5 * 2, 17)
# MANOVA: determinants, eigenvalues, and T2 for two groups of 13
E <- matrix(c(4, 2, 2, 5), 2); H <- matrix(c(4, 2, 2, 2), 2); eq(det(E) / det(E + H), 0.4); eq(prod(1 / (1 + eigen(solve(E, H))$values)), 0.4)
g <- gl(2, 13); Y <- cbind(rnorm(26) + (g == 1), rnorm(26), rnorm(26)); w <- summary(manova(Y ~ g), test = "Wilks")$stats["g", "Wilks"]
D <- colMeans(Y[g == 1, ]) - colMeans(Y[g == 2, ]); S <- (cov(Y[g == 1, ]) + cov(Y[g == 2, ])) / 2; T2 <- 13 / 2 * sum(D * solve(S, D)); eq(w, 1 / (1 + T2 / 24))
g <- gl(3, 10); a <- summary(manova(matrix(rnorm(120), 30) ~ g))$stats; eq(a[, "Df"], c(2, 27))
cat("20 practice questions: every figure confirmed\n")
