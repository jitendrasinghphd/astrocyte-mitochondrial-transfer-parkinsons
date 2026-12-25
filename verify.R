# Independent base-R calculation using the published plot coordinates.
m <- read.csv("marks.csv")
v <- with(m, maximum * (zero-y)/(zero-top))
d <- read.csv("study_data.csv")
stopifnot(nrow(m)==32, all(m$panel==d$panel), all(m$group==d$group),
          max(abs(v-d$estimate)) < 1e-7)
result <- read.csv("comparison.csv")
for (p in c("7B","8A","8B","8C")) {
  y <- m$y[m$panel==p][order(m$group[m$panel==p])]
  # The offset and scale cancel for a within-panel ratio.
  ratio <- function(a) 100*(a[2]-a[3])/(a[2]-a[1])
  shifts <- expand.grid(c(-1,1),c(-1,1),c(-1,1))
  limits <- range(apply(shifts,1,function(s) ratio(y[1:3]+s)))
  expected <- c(ratio(y),limits)
  actual <- unlist(result[result$panel==p, c("gap_pct","low","high")])
  stopifnot(length(actual)==3, max(abs(expected-actual))<1e-7)
  cat(sprintf("%s   %.1f%%   mark sensitivity %.1f to %.1f\n",p,expected[1],limits[1],limits[2]))
}
