# Every figure in the practice for twelve thin topics, checked by integration, linear algebra or R itself. Run: Rscript verify_syllabus_practice3.R
eq <- function(a, b, t = 1e-6) stopifnot(all.equal(as.numeric(a), as.numeric(b), tolerance = t))
I <- function(f, a, b) integrate(f, a, b, rel.tol = 1e-10)$value
# characteristic functions: X ~ N(2, 6), and the Poisson limit
for (t in c(.3, .8)) eq(I(function(x) cos(t * x) * dnorm(x, 2, sqrt(6)), -Inf, Inf), Re(exp(2i * t - 3 * t^2)), 1e-5)
z <- exp(0.7i) - 1; stopifnot(Mod((1 + 3 * z / 1e6)^1e6 - sum(dpois(0:80, 3) * exp(0.7i * 0:80))) < 1e-4); eq(exp(-1e4 * .1^2 / 2), 0, 1); stopifnot(exp(-1e4 * .1^2 / 2) < 1e-20)
# monotone functions
inv <- function(y) uniroot(function(x) x^3 + 2 * x - y, c(-9, 9), tol = 1e-13)$root; eq((inv(3 + 1e-4) - inv(3 - 1e-4)) / 2e-4, 1/5, 1e-5)
x <- seq(-20, 20, .001); m <- function(a) min(3 * x^2 + 2 * a * x + 3); stopifnot(m(3) > -1e-9, m(-3) > -1e-9, m(3.01) < 0, m(-3.01) < 0)
# integrals
n <- 1e6; eq(sum(n / (n^2 + (1:n)^2)), pi / 4, 1e-5); F <- function(x) I(function(t) sqrt(1 + t^3), 0, x^2); eq(round((F(1 + 1e-4) - F(1 - 1e-4)) / 2e-4, 2), 2.83)
eq(I(function(x) x^4 * exp(-2 * x), 0, Inf), .75); eq(I(function(x) x^3 * (1 - x)^2, 0, 1), 1/60); eq(round(I(function(x) sqrt(x) * exp(-x), 0, Inf), 3), .886)
# BIBD: efficiency, variance and error df from the designs themselves
info <- function(N, k, r) { C <- diag(nrow(N)) * r - N %*% t(N) / k; e <- eigen(C)$values; G <- MASS::ginv(C); list(v = G[1, 1] + G[2, 2] - 2 * G[1, 2]) }
N <- apply(combn(4, 2), 2, function(z) as.numeric(1:4 %in% z)); eq((2/3) / info(N, 2, 3)$v, 2/3)
g <- expand.grid(a = 0:2, b = 0:2); L <- list(g$a, g$b, (g$a + g$b) %% 3, (g$a + 2 * g$b) %% 3); N <- do.call(cbind, lapply(L, function(l) sapply(0:2, function(j) as.numeric(l == j))))
stopifnot(all((N %*% t(N))[upper.tri(diag(9))] == 1)); eq(6 * info(N, 3, 4)$v, 4)
B <- list(c(1,2,3),c(1,2,4),c(1,3,5),c(1,4,6),c(1,5,6),c(2,3,6),c(2,4,5),c(2,5,6),c(3,4,5),c(3,4,6)); d <- data.frame(b = gl(10, 3), t = factor(unlist(B))); stopifnot(all(table(d$t) == 5), all((function(M) M[upper.tri(M)])(tcrossprod(table(d$t, d$b))) == 2)); set.seed(1); stopifnot(lm(rnorm(30) ~ b + t, d)$df.residual == 15)
# proportions
eq(round(.2 + c(-1, 1) * 1.96 * sqrt(.16 / 400), 3), c(.161, .239)); stopifnot(ceiling(1.96^2 * .25 / .05^2) == 385)
eq(round(prop.test(0, 30, correct = FALSE)$conf.int[2], 3), .114); eq(round(binom.test(0, 30)$conf.int[2], 3), .116)
# mixed estimation as weighted least squares; random regressors
f <- lm(c(2, 5) ~ 1, weights = c(1, 2)); eq(coef(f), 4); eq(summary(f)$cov.unscaled, 1/3); eq(mean(9 / c(9, 18)), .75)
# sample autocorrelation, spectrum, mean vector
eq(round(acf(c(1, 3, 2, 6), plot = FALSE)$acf[2], 3), -.214); eq(1.96 / sqrt(400), .098); eq(I(function(u) (4 * cos(u))^2 / (2 * pi), -pi, pi), 8); eq(I(function(w) 0 * w + 2 / (2 * pi), -pi / 4, pi / 4) / 2, .25)
S <- matrix(c(4, 1, 1, 9), 2); eq(c(1, -1) %*% S %*% c(1, -1) / 11, 1); eq(36 * c(1, 1) %*% solve(diag(c(4, 9))) %*% c(1, 1), 13); eq(cov2cor(matrix(c(1, .6, .6, 1), 2) / 9)[1, 2], .6)
# R
stopifnot(-3^2 + 10 %/% 4 * 2 == -5, sum(c(1, 2, 3, 4, 5, 6) + c(10, 20)) == 111, identical(c(17 %% 5, 17 %/% 5), c(2, 3)))
cat("36 practice questions: every figure confirmed\n")
