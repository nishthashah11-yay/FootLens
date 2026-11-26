# ⚽ FootLens — Football Injury Intelligence & Analytics

## Mathematics for AI-II | Summative Assessment

**Student:** Nishtha Priyesh Shah  
**Registration Number:** 1000436  
**Programme:** IBCP Grade 12  
**School:** Aspee Nutan Academy  
**CRS:** Artificial Intelligence  

---

## 📌 Project Overview

**FootLens** is a football injury intelligence and analytics project designed to analyse injury patterns, recovery durations, player performance changes and team performance during player absences.

The project uses a cleaned football injury dataset and applies mathematical and statistical techniques to identify meaningful patterns within the data. The analysis is performed using Python in Google Colab and is presented through an interactive Streamlit dashboard.

FootLens combines **data cleaning, descriptive statistics, probability, correlation, regression and data visualisation** to investigate how injuries can affect individual players and their teams.

The project focuses on transforming raw injury records into understandable mathematical insights that can support evidence-based interpretation of football performance.

---

# 🎯 Project Objectives

The main objectives of FootLens are:

- To analyse patterns in football injuries.
- To investigate recovery durations across different injury types.
- To examine changes in player performance before and after injuries.
- To investigate relationships between player characteristics and recovery.
- To analyse the effect of player absences on team performance.
- To apply mathematical concepts to real-world football data.
- To communicate statistical findings through clear visualisations.
- To create an interactive dashboard for exploring the dataset.

---

# 🔎 Research Questions

The project investigates the following 10 research questions:

### RQ1
**Which clubs have the highest number of recorded injury incidents?**

### RQ2
**How does the number of recorded injuries change across seasons?**

### RQ3
**Which injury types are associated with the longest recovery periods?**

### RQ4
**Which months show the highest frequency of recorded injuries?**

### RQ5
**Is player age associated with recovery duration?**

### RQ6
**How does player performance change between the pre-injury and post-injury periods?**

### RQ7
**Which injury types are associated with the greatest post-injury performance decline?**

### RQ8
**Is the number of matches missed associated with team points earned during the player's absence?**

### RQ9
**Is team win percentage associated with average goal difference during recorded absences?**

### RQ10
**Is recovery duration associated with post-injury performance change?**

---

# 📊 Dataset

The project uses the cleaned football injury dataset:

```text
footlens_cleaned_injuries.csv
```

The dataset contains information related to:

- Players
- Clubs
- Positions
- Seasons
- Player age
- Injuries
- Injury dates
- Return dates
- Recovery duration
- Pre-injury performance
- Post-injury performance
- Performance change
- Matches missed
- Team results during absence
- Team points during absence
- Average goal difference
- FIFA/player ratings

The dataset is cleaned before analysis to ensure that numerical, date and categorical variables can be used consistently.

---

# 🧹 Data Cleaning

Before performing mathematical analysis, the dataset is processed using Python.

The main cleaning steps include:

### Missing Values

Missing values are identified and reported rather than being automatically replaced with invented values.

### Numerical Conversion

Numerical fields are converted into numeric data types so that mathematical calculations can be performed.

### Date Conversion

The injury and return dates are converted into date-time format.

### Recovery Duration

Recovery duration is calculated from the difference between the injury date and return date where required.

The formula used is:

```text
Recovery Duration = Date of Return − Date of Injury
```

### Performance Change

Player performance change is calculated using:

```text
Performance Change =
Post-Injury Performance − Pre-Injury Performance
```

A negative result represents a decline in performance, while a positive result represents an improvement.

### Match Results

Where match-result information is available, results are converted into points:

```text
Win  = 3 points
Draw = 1 point
Loss = 0 points
```

These values are then used to investigate team performance during player absences.

---

# 🧮 Mathematical Methods

FootLens applies several mathematical and statistical techniques.

## Descriptive Statistics

The project calculates:

- Mean
- Median
- Standard deviation
- Minimum
- Maximum
- Quartiles

These measures are used to understand the centre and spread of the data.

---

## Probability

Empirical probability is calculated using:

```text
P(Event) =
Number of favourable observations
----------------------------------
Total number of observations
```

This allows the likelihood of particular injury or recovery patterns to be investigated using the observed dataset.

---

## Conditional Probability

Conditional probability is used to investigate events within particular groups.

The general formula is:

```text
P(A | B) = P(A ∩ B)
           ---------
              P(B)
```

This can be used to examine questions such as the probability of a long recovery given a particular injury type.

---

# 📈 Correlation

Pearson's correlation coefficient is used to investigate the strength and direction of linear relationships between numerical variables.

The correlation coefficient ranges from:

```text
-1 ≤ r ≤ +1
```

A value closer to:

```text
+1 → strong positive relationship
 0 → little/no linear relationship
-1 → strong negative relationship
```

Correlation is used in FootLens to investigate relationships such as:

- Age vs recovery duration
- Matches missed vs team points
- Win percentage vs goal difference
- Recovery duration vs performance change

Correlation does **not** prove causation.

---

# 📉 Linear Regression

Simple linear regression is used to model relationships between selected numerical variables.

The general equation is:

```text
y = mx + c
```

where:

```text
m = slope
c = intercept
```

The regression model is used particularly for investigating the relationship between recovery duration and performance change.

The project also calculates **R²**, the coefficient of determination.

R² indicates the proportion of variation in the dependent variable that can be explained by the linear model.

---

# 📊 Data Visualisation

FootLens uses Python visualisation libraries to communicate mathematical findings.

Visualisations include:

- Bar charts
- Line graphs
- Box plots
- Scatter plots
- Regression plots
- Correlation heatmaps
- Distribution graphs

The visualisations allow patterns to be identified more easily than from numerical tables alone.

---

# 💻 Technologies Used

### Programming Language

```text
Python
```

### Libraries

```text
Pandas
NumPy
Matplotlib
Seaborn
Plotly
Streamlit
```

### Development Platforms

```text
Google Colab
GitHub
Streamlit Community Cloud
```

---

# 📁 Project Structure

The final project is organised as follows:

```text
FootLens/
│
├── app.py
├── requirements.txt
├── footlens_cleaned_injuries.csv
└── README.md
```

### `app.py`

Contains the interactive Streamlit dashboard.

### `requirements.txt`

Contains the Python dependencies required to run the Streamlit application.

### `footlens_cleaned_injuries.csv`

Contains the cleaned football injury dataset used by the application.

### `README.md`

Contains the project documentation, methodology and usage information.

---

# 🖥️ Streamlit Dashboard

The FootLens dashboard provides an interactive interface for exploring the injury dataset.

The dashboard contains the following sections:

```text
Overview
Descriptive Statistics
Probability
Relationships
Regression
Performance
Data & Method
Conclusions
```

Users can filter the dataset by variables such as:

- Season
- Club
- Position
- Injury family
- Age
- Recovery duration

The statistics and visualisations update according to the selected filters.

---

# 📌 Dashboard Features

## Overview

Provides a general summary of the dataset, including:

- Number of injury records
- Number of players
- Average recovery duration
- Average performance change
- Average matches missed

---

## Descriptive Statistics

Displays statistical summaries for important numerical variables.

The dashboard also provides:

- Recovery distributions
- Injury-type comparisons
- Recovery-duration comparisons

---

## Probability

Provides empirical and conditional probability analysis based on the selected dataset.

---

## Relationships

Provides a Pearson correlation matrix and allows different variables to be compared using scatter plots.

---

## Regression

Allows the user to select predictor and response variables.

The dashboard displays:

- Slope
- Intercept
- Pearson's r
- R²
- Regression equation
- Regression visualisation

---

## Performance

Compares player performance before and after injury.

The section includes:

- Pre-injury mean
- Post-injury mean
- Mean performance change
- Performance distributions
- Performance outcome categories
- Performance change by position

---

## Data & Method

Documents:

- Dataset variables
- Data-cleaning decisions
- Mathematical methods
- Missing values
- Filtered dataset records

The filtered dataset can also be downloaded.

---

## Conclusions

The dashboard produces evidence-based observations from the selected dataset.

The conclusions focus on:

- Most frequent injury types
- Recovery duration
- Performance changes
- Relationships between variables
- Limitations of the analysis

---

# ▶️ How to Run the Analysis in Google Colab

1. Open Google Colab.

2. Create a new notebook.

3. Paste the FootLens analysis code into a cell.

4. Run the cell.

5. Upload:

```text
footlens_cleaned_injuries.csv
```

6. The notebook will automatically perform the data cleaning, calculations, research-question analysis and visualisations.

7. The cleaned dataset can also be exported from the notebook.

---

# 🚀 How to Run the Streamlit Application

The Streamlit application can be deployed using GitHub and Streamlit Community Cloud.

The repository should contain:

```text
app.py
requirements.txt
footlens_cleaned_injuries.csv
README.md
```

The Streamlit application automatically reads the CSV file when it is located in the same repository as `app.py`.

---

# ⚠️ Limitations

Although FootLens provides useful mathematical insights, there are several limitations.

### Dataset limitation

The conclusions are limited to the records contained within the supplied dataset.

### Missing information

Some observations may not contain complete performance, match or recovery information.

### Correlation does not imply causation

A statistical relationship between two variables does not demonstrate that one variable directly causes another.

### Sample representation

The dataset may not represent every football league, club, player or injury situation.

### Performance variability

Player performance can be affected by many factors beyond injury, such as opposition, tactics, playing time, team quality and individual form.

Therefore, FootLens should be viewed as an analytical tool rather than a system that determines the exact cause of an injury or performance change.

---

# 🔐 Data Handling

The analysis uses the supplied cleaned dataset.

No personal medical diagnosis is produced by FootLens.

The project is intended for educational data analysis and mathematical investigation.

---

# 🎯 Project Outcome

FootLens demonstrates how mathematical and statistical techniques can be applied to a real-world football dataset.

The project transforms injury records into:

```text
Raw Data
    ↓
Data Cleaning
    ↓
Feature Engineering
    ↓
Descriptive Statistics
    ↓
Probability
    ↓
Correlation
    ↓
Regression
    ↓
Visualisation
    ↓
Research Findings
    ↓
Interactive Dashboard
```

The final system provides an interactive way to investigate injury patterns, recovery durations, player performance and team outcomes while maintaining a clear connection between the mathematical calculations and their real-world football context.

---

# 👩‍💻 Author

**Nishtha Priyesh Shah**

IBCP Grade 12  
Aspee Nutan Academy  
Registration Number: 1000436  
CRS: Artificial Intelligence

---

# 📚 Project Category

```text
Mathematics for AI-II
Football Analytics
Data Science
Statistical Analysis
Artificial Intelligence
Data Visualisation
```

---

## FootLens ⚽

**Turning football injury data into mathematical insight.**
