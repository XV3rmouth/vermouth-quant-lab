[한국어](README.md) | **English**

# Matrix Factorization and Recommender Systems

## Two views of recommendation

Content-based recommendation learns relationships between item attributes and user preferences. Collaborative filtering instead learns preference structure from interactions. Matrix factorization is a common approach to learning latent features.

A fully observed matrix admits a singular value decomposition $A=U\Sigma V^\top$. Truncating to the largest k singular values gives an optimal rank-k approximation in Frobenius norm.

Missing ratings, however, are not zero ratings. Zero-imputation followed by SVD introduces an additional assumption; it is not equivalent to optimizing loss only on observed ratings.

## Latent factors with an observation mask

Predict a rating as $\hat r_{ij}=\mu+b_i+c_j+p_i^\top q_j$. Let $\Omega$ denote observed user-item pairs. One regularized objective is

$$\sum_{(i,j)\in\Omega}(r_{ij}-\hat r_{ij})^2+\lambda\left(\sum_i(\|p_i\|^2+b_i^2)+\sum_j(\|q_j\|^2+c_j^2)\right)$$

Unobserved pairs are not forced to have zero targets, and regularization mitigates extreme latent factor estimates. Latent axes are generally rotationally non-identifiable; do not assign direct economic meaning without further evidence.

## Validation and financial interpretation

- Separate training and evaluation interactions; compare with global-average or popularity baselines.
- Use metrics appropriate to the target: RMSE for rating prediction, Recall@K or NDCG@K for ranking.
- Distinguish cold-start limitations, selection bias in observed interactions, and changes over time.
- Related decompositions may explore common movements among securities, but rating prediction differs from future-return prediction. Fit scaling and latent axes only on pre-evaluation data.

Further reading: Koren, Bell and Volinsky (2009), *Matrix Factorization Techniques for Recommender Systems*.

[Back to Learning Notes](../README.en.md)
