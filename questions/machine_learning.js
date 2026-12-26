window.BANK = (window.BANK || []).concat(
[
  {
    "id": "ml-overfitting-signs",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Easy",
    "topic": "Overfitting and underfitting",
    "title": "Reading training vs test scores",
    "prompt": "A credit default model scores 99% accuracy on the training data and 71% on held-out test data. What is the most likely problem?",
    "options": [
      "Overfitting: the model memorized the training data",
      "Underfitting: the model is too simple",
      "Data leakage from the test set into training",
      "The test set is too large"
    ],
    "answer": 0,
    "explanations": [
      "Correct. A big gap between training and test performance is the classic sign of overfitting (high variance). Fixes: simpler model, regularization, more data.",
      "Underfitting shows as poor scores on both training and test data.",
      "Leakage usually makes test scores look too good, not much worse than training.",
      "A larger test set gives a more reliable estimate; it doesn't cause a gap."
    ],
    "approach": [
      "Compare the two scores: high train and low test = overfitting; low on both = underfitting."
    ]
  },
  {
    "id": "ml-train-test-why",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Easy",
    "topic": "Train/test split",
    "title": "Why hold out a test set",
    "prompt": "Why do we evaluate a model on a test set it never saw during training?",
    "options": [
      "To make training faster",
      "To estimate how well it will do on new data",
      "To increase the training accuracy",
      "Because scikit-learn requires it"
    ],
    "answer": 1,
    "explanations": [
      "Splitting doesn't meaningfully speed anything up, and that isn't its purpose.",
      "Correct. Scores on data the model trained on are optimistic. A held-out set estimates performance on new data.",
      "Holding data out leaves less to train on; it doesn't raise training accuracy.",
      "scikit-learn doesn't require a split; it's good practice, not a rule of the library."
    ],
    "approach": [
      "The test set stands in for future data. Never use it for training or tuning."
    ]
  },
  {
    "id": "ml-cross-validation",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Easy",
    "topic": "Cross-validation",
    "title": "What 5-fold cross-validation does",
    "prompt": "What does 5-fold cross-validation do?",
    "options": [
      "Trains 5 different algorithms and keeps the best",
      "Trains the model 5 times on all of the data",
      "Splits the data into 5 parts, trains on 4 and tests on 1, rotating so each part is tested once, then averages",
      "Removes 5% of the data as outliers"
    ],
    "answer": 2,
    "explanations": [
      "That's model selection, which cross-validation can support, but it isn't what k-fold means.",
      "Training on all the data leaves nothing to test on.",
      "Correct. Every row is used for testing exactly once, and the average of the 5 scores is a steadier estimate than one split.",
      "Cross-validation has nothing to do with removing outliers."
    ],
    "approach": [
      "k folds: k models, each tested on a different fold. Average the k scores."
    ]
  },
  {
    "id": "ml-bias-variance",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Bias and variance",
    "title": "A deep tree vs a shallow tree",
    "prompt": "Compared with a decision tree limited to depth 2, an unlimited-depth decision tree typically has:",
    "options": [
      "Lower bias and lower variance",
      "Higher bias and lower variance",
      "Higher bias and higher variance",
      "Lower bias and higher variance"
    ],
    "answer": 3,
    "explanations": [
      "There's a trade-off: more flexibility lowers bias but raises variance.",
      "That describes the shallow tree: too simple (biased) but stable.",
      "More flexibility lowers bias; it doesn't raise both.",
      "Correct. A deep tree can fit the training data very closely (low bias) but changes a lot with small changes in the data (high variance)."
    ],
    "approach": [
      "More complex model: bias down, variance up. Simpler model: bias up, variance down."
    ]
  },
  {
    "id": "ml-regularization",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Regularization",
    "title": "L1 vs L2 regularization",
    "prompt": "Which statement about Lasso (L1) and Ridge (L2) regression is true?",
    "options": [
      "Lasso can set some coefficients exactly to zero, so it also selects features",
      "Ridge sets many coefficients exactly to zero",
      "Both remove the need to scale features",
      "Regularization increases overfitting"
    ],
    "answer": 0,
    "explanations": [
      "Correct. The L1 penalty can push coefficients to exactly zero, dropping those features. L2 shrinks all of them smoothly.",
      "Ridge shrinks coefficients toward zero but rarely makes them exactly zero.",
      "Penalties depend on coefficient size, so features should be scaled first.",
      "Regularization reduces overfitting by penalizing large coefficients."
    ],
    "approach": [
      "L1 (Lasso): sparse, does feature selection. L2 (Ridge): shrinks everything, handles correlated features well."
    ]
  },
  {
    "id": "ml-leakage",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Data leakage",
    "title": "Spotting leakage",
    "prompt": "A model predicting whether a loan will default includes the feature `days_past_due_at_closing`. It scores 0.99 AUC. What's wrong?",
    "options": [
      "Nothing; the model is excellent",
      "The feature is only known after the outcome, so it leaks the answer",
      "AUC can't go above 0.9",
      "The model needs more features"
    ],
    "answer": 1,
    "explanations": [
      "A near-perfect score from a feature like this is a red flag, not a success.",
      "Correct. Data leakage: the feature is recorded after the loan has (or hasn't) defaulted, so it won't exist when making real predictions.",
      "AUC can reach 1.0; the problem is how the score was achieved.",
      "Adding features doesn't fix using information from the future."
    ],
    "approach": [
      "Ask for each feature: would I know this at the moment I make the prediction?"
    ]
  },
  {
    "id": "ml-scaling",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Feature scaling",
    "title": "Which model needs scaling",
    "prompt": "Features are `income` (thousands to millions) and `num_accounts` (1 to 10). For which model does scaling the features matter most?",
    "options": [
      "Decision tree",
      "Random forest",
      "k-nearest neighbors",
      "None of them; scaling never matters"
    ],
    "answer": 2,
    "explanations": [
      "Trees split one feature at a time on thresholds, so the scale of a feature doesn't change the splits.",
      "A random forest is many trees, so it's also unaffected by scaling.",
      "Correct. kNN uses distances, and income's huge range would dominate the distance. Scale first (for example StandardScaler).",
      "Scaling matters for distance-based and gradient-based models: kNN, SVM, k-means, regularized regression."
    ],
    "approach": [
      "Distances or penalties on coefficients: scale. Tree-based models: no need."
    ]
  },
  {
    "id": "ml-imbalance-accuracy",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Metrics: class imbalance",
    "title": "99% accuracy on fraud",
    "prompt": "Only 1% of transactions are fraud. A model predicts \"not fraud\" for every transaction. Which is true?",
    "options": [
      "It's a strong model with 99% accuracy",
      "Its recall for fraud is 99%",
      "Its precision for fraud is 100%",
      "Its accuracy is 99% but its recall for fraud is 0%"
    ],
    "answer": 3,
    "explanations": [
      "99% accuracy here is useless: it never catches fraud.",
      "Recall is the share of actual fraud it catches, which is none.",
      "It never predicts fraud, so precision is undefined (0 / 0), not 100%.",
      "Correct. It's right on the 99% legitimate transactions, so accuracy is 99%, but it finds none of the fraud, so recall = 0 / all fraud = 0%."
    ],
    "approach": [
      "With imbalanced classes, look at recall, precision, F1 or PR-AUC instead of accuracy."
    ]
  },
  {
    "id": "ml-precision-recall",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Metrics: precision and recall",
    "title": "Precision and recall from counts",
    "prompt": "A fraud model flags 50 transactions. 40 of them are really fraud. There were 80 fraudulent transactions in total. What are its precision and recall?",
    "options": [
      "Precision 80%, recall 50%",
      "Precision 40%, recall 50%",
      "Precision 80%, recall 62.5%",
      "Precision 50%, recall 80%"
    ],
    "answer": 0,
    "explanations": [
      "Correct. Precision = true positives / flagged = 40 / 50 = 80%. Recall = true positives / actual fraud = 40 / 80 = 50%.",
      "40% isn't a ratio of any of the counts that matter here.",
      "62.5% would be 50 / 80, which divides the flags by the frauds.",
      "These numbers mix up the counts."
    ],
    "approach": [
      "Precision: of what I flagged, how much was right? Recall: of what was really there, how much did I catch?"
    ]
  },
  {
    "id": "ml-roc-auc",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Hard",
    "topic": "Metrics: ROC and AUC",
    "title": "What an AUC of 0.5 means",
    "prompt": "A classifier has a ROC AUC of 0.5. What does that mean?",
    "options": [
      "It's perfect",
      "It ranks a random positive above a random negative only half the time, no better than guessing",
      "It's right on 50% of predictions at every threshold",
      "Half the features are useless"
    ],
    "answer": 1,
    "explanations": [
      "A perfect classifier has AUC 1.0.",
      "Correct. AUC is the probability that the model scores a random positive higher than a random negative. 0.5 is a coin flip.",
      "AUC summarizes ranking across all thresholds; it isn't accuracy at each one.",
      "AUC says nothing about individual features."
    ],
    "approach": [
      "AUC: 1.0 perfect, 0.5 random, below 0.5 worse than random (flip the predictions)."
    ]
  },
  {
    "id": "ml-logistic-output",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Easy",
    "topic": "Logistic regression",
    "title": "What logistic regression outputs",
    "prompt": "What does a logistic regression model output before you choose a threshold?",
    "options": [
      "Any real number, like linear regression",
      "A class label only",
      "A probability between 0 and 1",
      "The number of clusters"
    ],
    "answer": 2,
    "explanations": [
      "The sigmoid squeezes the output into the range 0 to 1.",
      "predict gives labels, but only after applying a threshold to the probability.",
      "Correct. It passes a linear combination through the sigmoid, giving a probability. A threshold (often 0.5) turns it into a class; in scikit-learn that's predict_proba vs predict.",
      "Logistic regression is a classifier, not a clustering method."
    ],
    "approach": [
      "Logistic regression is for classification despite the name. predict_proba gives probabilities; predict applies 0.5."
    ]
  },
  {
    "id": "ml-random-forest",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Trees and ensembles",
    "title": "Why a random forest beats one tree",
    "prompt": "Why does a random forest usually generalize better than a single deep decision tree?",
    "options": [
      "It uses deeper trees",
      "It needs no training data",
      "It never overfits",
      "It averages many trees trained on bootstrapped samples with random feature subsets, which lowers variance"
    ],
    "answer": 3,
    "explanations": [
      "The individual trees are often just as deep; depth isn't the reason.",
      "Every supervised model needs training data.",
      "It can still overfit, just less than one tree.",
      "Correct. Bagging plus random feature selection makes the trees different from each other, and averaging different errors reduces variance."
    ],
    "approach": [
      "Bagging (bootstrap aggregation) reduces variance. Boosting (like gradient boosting) builds trees one after another to reduce bias."
    ]
  },
  {
    "id": "ml-kmeans",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Easy",
    "topic": "Clustering",
    "title": "What k-means needs",
    "prompt": "Which is true about k-means clustering?",
    "options": [
      "You choose the number of clusters k before running it",
      "It needs labeled data",
      "It always finds the best possible clusters",
      "It works well on any cluster shape"
    ],
    "answer": 0,
    "explanations": [
      "Correct. k is set in advance; methods like the elbow plot or silhouette score help choose it.",
      "k-means is unsupervised: no labels.",
      "It can get stuck in a local optimum, which is why it's run several times with different starting points (n_init).",
      "It assumes roughly round clusters of similar size."
    ],
    "approach": [
      "k-means: unsupervised, pick k, sensitive to scale and starting points, prefers round clusters."
    ]
  },
  {
    "id": "ml-fit-transform",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Hard",
    "topic": "scikit-learn workflow",
    "title": "Fitting a scaler correctly",
    "prompt": "You're standardizing features with `StandardScaler`. What's the correct way to apply it?",
    "options": [
      "fit_transform on the full dataset, then split into train and test",
      "fit_transform on the training set, then transform (not fit) the test set",
      "fit_transform on the test set, then transform the training set",
      "fit_transform on train and on test separately"
    ],
    "answer": 1,
    "explanations": [
      "Fitting on all the data lets test-set statistics (mean, SD) leak into training.",
      "Correct. Learn the mean and SD from training data only, then apply those same numbers to the test set. A Pipeline does this automatically.",
      "The test set must never be used to fit anything.",
      "Fitting twice scales train and test with different numbers, so they aren't comparable."
    ],
    "approach": [
      "Fit on train only; transform everything else with what you learned. Put preprocessing in a Pipeline to avoid mistakes."
    ]
  },
  {
    "id": "ml-r-squared",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Regression metrics",
    "title": "Interpreting R²",
    "prompt": "A linear regression predicting customer spending has R² = 0.64 on the test set. What does this mean?",
    "options": [
      "64% of predictions are exactly right",
      "The correlation between features is 0.64",
      "The model explains about 64% of the variance in spending",
      "The model is 64% likely to be correct"
    ],
    "answer": 2,
    "explanations": [
      "R² isn't the share of exactly correct predictions.",
      "R² is about predictions vs the target, not features vs each other.",
      "Correct. R² is the share of the variation in the target explained by the model. (In simple linear regression it's the square of the correlation r = 0.8.)",
      "R² is not a probability."
    ],
    "approach": [
      "R² = 1 − (unexplained variance / total variance). 1 is perfect, 0 is no better than predicting the mean."
    ]
  },
  {
    "id": "ml-cv-selection-leak",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Hard",
    "topic": "Data leakage",
    "title": "Feature selection before cross-validation",
    "prompt": "An analyst has 2,000 loans and 5,000 candidate features. She picks the 20 features most correlated with default using all 2,000 rows, then runs 5-fold cross-validation on a model using those 20 features and gets 0.92 AUC. Why is the 0.92 likely too optimistic?",
    "options": [
      "Five folds are too few for 2,000 rows",
      "AUC is the wrong metric for default prediction",
      "Twenty features is too many for logistic regression",
      "The selection step saw the labels of every validation fold, so it leaked information. Put the selection inside a Pipeline so it is refit on each training fold"
    ],
    "answer": 3,
    "explanations": [
      "Five folds is a normal choice. The fold count is not what inflates the score.",
      "AUC is a reasonable ranking metric here. The problem is how the features were chosen.",
      "Twenty features on 2,000 rows is fine. The issue is that the features were chosen with the validation labels.",
      "Correct. With 5,000 candidates, some will correlate with default by chance in this sample. Choosing them on all rows means each validation fold helped pick the features. Every data-dependent step (scaling, imputing, selecting, encoding) belongs inside the cross-validation loop, which a scikit-learn Pipeline does for you."
    ],
    "approach": [
      "Ask of every preprocessing step: did it look at rows that are later used for validation or test?",
      "If yes, it leaks. Wrap it in a Pipeline so cross_val_score refits it on each training fold."
    ]
  },
  {
    "id": "ml-imbalance-resampling",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Metrics: class imbalance",
    "title": "Handling a 0.5% fraud rate",
    "prompt": "Fraud is 0.5% of transactions. Which plan is sound?",
    "options": [
      "Oversample fraud (for example with SMOTE) on the whole dataset, then split into train and test",
      "Downsample the test set to 50% fraud so the evaluation is balanced",
      "Report accuracy, since it summarizes all four cells of the confusion matrix",
      "Use class weights (or resample only the training folds), and evaluate on untouched validation data with the real fraud rate using PR AUC or recall at a fixed precision"
    ],
    "answer": 3,
    "explanations": [
      "Resampling before the split puts copies or near-copies of the same fraud cases in both train and test. That is leakage, and the test score will look far better than reality.",
      "The model will run on data with 0.5% fraud. A balanced test set inflates precision and hides the real false alarm load.",
      "With 0.5% fraud, a model that never flags anything is 99.5% accurate. Accuracy is the wrong summary here.",
      "Correct. Rebalancing is a training trick only. Evaluation must reflect the real class mix, with metrics that focus on the rare class."
    ],
    "approach": [
      "Change the training data or loss (class_weight='balanced', undersampling, SMOTE) only inside training folds.",
      "Keep validation and test at the real base rate.",
      "Use PR AUC, recall at a fixed precision, or cost-weighted metrics instead of accuracy."
    ]
  },
  {
    "id": "ml-roc-vs-pr",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Hard",
    "topic": "Metrics: ROC and AUC",
    "title": "High ROC AUC, low precision",
    "prompt": "A fraud model has ROC AUC 0.95, yet at the threshold the team picked, only 8% of flagged transactions are fraud. Fraud is 0.2% of transactions. What explains this?",
    "options": [
      "The model must be overfit, because a 0.95 AUC model cannot have 8% precision",
      "The ROC AUC was computed incorrectly",
      "With so few positives, even a small false positive rate means false alarms far outnumber true frauds. ROC hides this; a precision-recall curve (PR AUC) shows it",
      "Precision and ROC AUC measure the same thing, so one of the numbers is a typo"
    ],
    "answer": 2,
    "explanations": [
      "Nothing here points to overfitting. A good ranking model can still have low precision when positives are rare.",
      "Both numbers can be correct at once. That is the point of the question.",
      "Correct. Example: 1,000,000 transactions, 2,000 fraud. Catching 1,600 (80% recall) with a 1.8% false positive rate flags about 18,000 normal ones, so precision is 1,600 / 19,600, about 8%. The false positive rate looks tiny on a ROC curve.",
      "ROC uses the false positive rate (out of all negatives); precision divides by everything flagged. They answer different questions."
    ],
    "approach": [
      "ROC AUC: how well the model ranks a random positive above a random negative. Insensitive to the base rate.",
      "Precision depends heavily on the base rate. With rare positives, look at the precision-recall curve.",
      "Translate rates into counts with a concrete population to see the real number of false alarms."
    ]
  },
  {
    "id": "ml-f1-by-hand",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Metrics: precision and recall",
    "title": "F1 from the confusion matrix",
    "prompt": "A loan default model has TP = 30, FP = 10 and FN = 30. What is its F1 score?",
    "options": [
      "0.6",
      "0.625",
      "0.5",
      "0.75"
    ],
    "answer": 0,
    "explanations": [
      "Correct. Precision = 30 / 40 = 0.75. Recall = 30 / 60 = 0.5. F1 = 2 x 0.75 x 0.5 / (0.75 + 0.5) = 0.75 / 1.25 = 0.6.",
      "That is the plain average of precision and recall. F1 is the harmonic mean, which is pulled toward the smaller one.",
      "That is recall alone (30 / 60).",
      "That is precision alone (30 / 40)."
    ],
    "approach": [
      "Precision = TP / (TP + FP). Recall = TP / (TP + FN).",
      "F1 = 2PR / (P + R), equivalently 2TP / (2TP + FP + FN) = 60 / 100 here.",
      "F1 is always at or below the arithmetic mean of P and R."
    ],
    "check": {
      "compute": "2*30/(2*30+10+30)",
      "values": [
        "0.6",
        "0.625",
        "0.5",
        "0.75"
      ]
    }
  },
  {
    "id": "ml-logistic-odds",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Logistic regression",
    "title": "Reading a logistic coefficient",
    "prompt": "In a logistic regression for loan default, the feature `had_late_payment` (0 or 1) has coefficient 0.69, which is about ln 2. Holding the other features fixed, what does it mean?",
    "options": [
      "Having a late payment roughly doubles the odds of default",
      "Having a late payment raises the probability of default by 0.69",
      "Having a late payment doubles the probability of default",
      "Having a late payment raises the probability of default by 69 percentage points"
    ],
    "answer": 0,
    "explanations": [
      "Correct. Logistic regression is linear in the log-odds. A coefficient b multiplies the odds by e^b, and e^0.69 is about 2.",
      "Coefficients are on the log-odds scale, not the probability scale. A probability can't rise by 0.69 from most starting points anyway.",
      "Odds and probability are different. Doubling odds from 0.25 to 0.5 moves probability from 20% to 33%, not to 40%.",
      "Same mistake as reading it as a probability change. The effect on probability depends on where you start."
    ],
    "approach": [
      "Logistic regression: log(p / (1 - p)) = b0 + b1 x1 + ...",
      "A one-unit increase in x multiplies the odds by e^b (the odds ratio).",
      "To talk about probability, pick a starting probability and convert."
    ]
  },
  {
    "id": "ml-high-cardinality",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Feature engineering",
    "title": "A feature with 50,000 categories",
    "prompt": "A default model for a linear classifier has a `merchant_id` feature with 50,000 distinct values, many seen only a few times. Which approach is sound?",
    "options": [
      "Label encode merchant_id as integers 1 to 50,000 and use it as one numeric feature",
      "Target encode with each merchant's default rate computed on the full training set, including each row's own label",
      "One-hot encode every value with no grouping; rare merchants are no problem",
      "Group rare merchants into an 'other' category (or use out-of-fold target encoding), then encode, so the model gets stable, non-leaky signals"
    ],
    "answer": 3,
    "explanations": [
      "Integer codes invent an order and distances between merchants that mean nothing. A linear model would treat merchant 40,000 as 'bigger' than merchant 3.",
      "Using each row's own label in its encoding leaks the answer. Rare merchants get an encoding that nearly equals their label, so training scores look great and test scores collapse.",
      "50,000 mostly-empty columns let the model memorize rare merchants (high variance) and can't handle merchants that first appear in production unless set up for it.",
      "Correct. In scikit-learn, OneHotEncoder(min_frequency=..., handle_unknown='infrequent_if_exist', sparse_output=True) groups rare values. Target encoding must be computed out of fold (TargetEncoder does this with cross fitting)."
    ],
    "approach": [
      "Low cardinality: one-hot is fine.",
      "High cardinality: group rare values, hash, or target encode out of fold.",
      "Never let a row's own label feed into its own feature."
    ]
  },
  {
    "id": "ml-feature-importance",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Hard",
    "topic": "Trees and ensembles",
    "title": "Reading random forest importances",
    "prompt": "A random forest for churn ranks `customer_id` as its third most important feature by the default impurity-based importance. What is the best reading?",
    "options": [
      "Customer ID truly drives churn, so keep it",
      "Impurity importance is biased toward features with many unique values and is measured on training data. Check with permutation importance on validation data, and drop the ID",
      "The forest is underfitting",
      "Importance proves the feature causes churn"
    ],
    "answer": 1,
    "explanations": [
      "An ID has no meaning a model can use on new customers. It ranks high because it allows many splits that memorize training rows.",
      "Correct. Impurity-based importance rewards high-cardinality features and reflects training fit. Permutation importance on held-out data measures how much the score drops when the feature is shuffled.",
      "Memorizing IDs is a sign of overfitting, not underfitting.",
      "Importance only says the model used the feature. It says nothing about cause, and correlated features can share or swap importance."
    ],
    "approach": [
      "Prefer permutation importance on validation data (sklearn.inspection.permutation_importance).",
      "Watch for IDs, timestamps and other high-cardinality columns.",
      "Correlated features split importance between them; dropping one can move importance to the other."
    ]
  },
  {
    "id": "ml-test-set-tuning",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Easy",
    "topic": "Train/test split",
    "title": "Picking the best of 40 on the test set",
    "prompt": "An analyst tries 40 hyperparameter settings, picks the one with the best test set score, and reports that score as the expected performance. What is wrong?",
    "options": [
      "Nothing, as long as the test set is large",
      "The test set was used to choose the model, so its score is optimistically biased. Tune on a validation set or with cross-validation, then score the chosen model on the test set once",
      "40 settings is too few to find a good model",
      "The analyst should have picked the setting with the best training score"
    ],
    "answer": 1,
    "explanations": [
      "A large test set reduces noise but does not remove the selection bias: picking the max of 40 noisy scores favors lucky ones.",
      "Correct. Once you choose based on a set, it is no longer an unbiased estimate. Keep the test set for one final check.",
      "The number of settings is not the issue. More settings make the bias worse, not better.",
      "The training score rewards overfitting. Selection should use validation data."
    ],
    "approach": [
      "Train: fit. Validation or CV: choose. Test: report once.",
      "Any decision made by looking at a dataset makes its score optimistic."
    ]
  },
  {
    "id": "ml-kmeans-scaling",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Medium",
    "topic": "Clustering",
    "title": "k-means dominated by one feature",
    "prompt": "You run k-means on customers using annual income (in dollars, about 20,000 to 300,000) and age (about 18 to 90). The clusters split customers only by income. What is the best fix?",
    "options": [
      "Increase k until age shows up",
      "Run more iterations",
      "Standardize the features first; k-means uses Euclidean distance, so the feature with the biggest numbers dominates",
      "Switch to a random forest"
    ],
    "answer": 2,
    "explanations": [
      "More clusters still split on income, because distance is still almost all income.",
      "k-means already converged. More iterations give the same answer.",
      "Correct. After scaling (for example StandardScaler), a one-SD difference in age counts as much as a one-SD difference in income. Then choose k with the elbow method or the silhouette score.",
      "A random forest is supervised and needs labels. This is an unsupervised clustering task."
    ],
    "approach": [
      "Distance-based methods (k-means, k-NN, PCA) need features on comparable scales.",
      "Scale first, then pick k (elbow or silhouette)."
    ]
  },
  {
    "id": "ml-calibration",
    "section": "ml",
    "type": "mcq",
    "difficulty": "Hard",
    "topic": "Metrics: probabilities",
    "title": "Scores that are not probabilities",
    "prompt": "A fraud model's scores are used as probabilities: expected loss = score x amount. Among transactions scored about 0.8, only 30% turn out to be fraud. What is the issue and the fix?",
    "options": [
      "The model's ranking must be poor, so retrain with more features",
      "Precision at a threshold of 0.8 must be exactly 80%",
      "The scores are poorly calibrated (overconfident). Ranking may still be good, but calibrate on held-out data (Platt scaling or isotonic regression) before using them as probabilities",
      "Nothing is wrong, since scores only need to rank transactions"
    ],
    "answer": 2,
    "explanations": [
      "Calibration and ranking are different. A model can rank well (high AUC) and still give probabilities that are too high.",
      "A score of 0.8 is not a guarantee of 80% precision. That only holds if the model is calibrated, which is exactly what failed here.",
      "Correct. Calibration means a score of 0.8 is right about 80% of the time. Fix it with CalibratedClassifierCV or by fitting a calibration curve on validation data. Check with a reliability diagram or the Brier score.",
      "Ranking is enough for picking a threshold, but here the scores feed a dollar calculation. Overconfident scores overstate expected loss."
    ],
    "approach": [
      "Ranking quality (AUC) and calibration are separate properties.",
      "If scores are used as probabilities (expected loss, pricing), check calibration with a reliability curve.",
      "Boosted trees and SVMs are often miscalibrated; logistic regression usually is close."
    ]
  }
]
);
