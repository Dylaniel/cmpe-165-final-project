# Assignment text (verbatim)

Copied from Canvas without changes, except that the "Links to an external site." text Canvas adds when copying is left out. Spelling is kept as written. The text is in a plain-text block so its line breaks show as written.

```text
Stock Portfolio Suggestion Engine
Total: 150 marks

1. Project Objective
Build a simple educational application that suggests a stock portfolio based on:

Investment amount
User-selected risk profile
Historical stock data
Portfolio diversification
The application should help a beginner understand the relationship between return, risk, and diversification.

The application must provide educational information only. It must not execute trades or guarantee investment returns.

Students may use real-world data from:

yfinance
Alpha Vantage
Nasdaq Data Link
Kaggle datasets
Students must document the data source, stocks used, historical period, and data-cleaning steps. Students may use AI tools to assist with coding, debugging, documentation, and learning. However, the application must not call an AI API to generate the portfolio strategy, select stocks, or produce investment recommendations during runtime.

2. Real-World Use Case
A financial-literacy organization wants to help first-time investors understand basic portfolio construction.

A user enters an investment amount and selects one of the following risk profiles:

Conservative
Balanced
Growth
The system analyzes historical stock data and suggests a portfolio of four stocks. You can come up with intelligent strategies to conform to the above risk profiles.

No login or user account is required.

3. Project Scope and Data
Each group must use:

Up to 20 stocks
At least three industry sectors
Approximately one year of historical price data
Adjusted closing prices where available
A consistent, documented dataset
The application must calculate:

Historical return
Sector classification
Portfolio return
Students may use Python, Streamlit, Flask, or another approved technology.

Required definitions:

Historical return = (Final adjusted closing price − Initial adjusted closing price) / Initial adjusted closing price

Sector classification = The sector label provided by the selected data source. Students must document the source of the sector information.

Portfolio return = The weighted sum of the individual stock returns.

4. Required Features
A. User Input
The user must be able to enter:

Investment amount
Risk profile
The system must handle invalid inputs such as blank, negative, or non-numeric values.

B. Stock Analysis
The application must display:

Ticker and company name
Sector
Historical return
C. Portfolio Suggestion
The application must suggest four stocks based on the selected risk profile.

Each group must decide and explain its own suggestion strategy. A group may use historical return, sector diversification, equal or unequal allocation, a scoring system, or another reasonable approach. No specific formula or strategy is prescribed.

Each group must define what the following risk profiles mean within its own strategy:

Conservative
Balanced
Growth
The suggested portfolio must:

Include four stocks
Include at least three sectors
Allocate 100% of the investment
Display percentage and dollar allocations
Explain why the stocks were selected
Explain how the risk profile affected the suggestion
D. Comparison and Scenario

The suggested portfolio must be compared with an equal-weight portfolio using historical return and estimated final investment value.

The application must also show one hypothetical scenario:

What happens if all selected stocks decline by 10%?

The result must show the estimated loss and remaining portfolio value.

5. Project Focus
Focus on completing and testing the required features.

Students should prioritize:

Correct calculations
A working portfolio suggestion
A clear and explainable strategy
Proper testing
A clean user interface
Complete documentation
Additional features are optional and should only be attempted after the required features are complete.

6. Report Requirements
The report should be approximately 1,500–2,000 words and include:

Problem and target users
Project objective and requirements
Project scope and assumptions
Data source and historical period
Stock-analysis calculations
Portfolio-suggestion strategy, including how the risk profiles influence the suggestions
Architecture and application design, including:
One simple architecture diagram
The chosen architecture and the reason for selecting it
Four to six application modules and their responsibilities
How the main modules interact
One design pattern used or considered
The benefits and trade-offs of the selected design pattern
Acceptance criteria, including six to eight testable criteria for the main features
Testing and calculation verification
At least four project risks and their responses
Ethical concerns and product limitations
AI-assisted development
Final reflection on the project
The report should explain:

Why the selected portfolio strategy was used
How the architecture and modules support the required features
Why the design pattern was selected or rejected
How the team verified that the application works correctly
How the acceptance criteria were tested
7. GitHub Submission
Submit only the GitHub repository URL through Canvas.

The final report and presentation slides are separate deliverables. Both must be uploaded to the GitHub repository. The one-minute Loom video URL must be added to the repository's README.md file.

The repository must include:

- Source code
- Dataset or data-source instructions
- Final report
- Presentation slides
- Test cases and results
- Calculation verification
- Screenshots, if applicable
- AI-use disclosure
- Clean and organized README.md

The README must include the project description, team-member names, features, setup instructions, dependencies, data-source information, report link, presentation link, Loom video link.

8. Lightening Presentation
Each group must give a presentation of no more than 10 minutes using no more than 10 slides. This will be an in-class presentation. In the presentation, specify details about the software architecture used, the software modules used, the APIs exposed by the internal modules and details about the various categories of acceptance criteria used to test the software.

The presentation should cover:

Real-world problem
How the application works
Requirements, System Model, System Architecture and major modules
Portfolio-suggestion strategy
One important design decision
Testing categories, results and limitations
Presentation slides must also be uploaded to the GitHub repository.

Each group must also submit a Loom video of no more than 1 minute showing the application running. The Loom URL must be included in README.md.

9. Minimum Acceptance Criteria
The project must:

Run using the documented data source
Accept an investment amount and risk profile
Calculate historical return and portfolio return
Display sector classifications
Suggest four stocks
Include at least three sectors
Allocate 100% of the investment
Display percentage and dollar allocations
Compare the suggestion with an equal-weight portfolio
Include the 10% decline scenario
Handle invalid inputs
Explain the selected strategy and limitations

10. Grading — 150 Marks
Area | Marks
Problem definition and requirements | 10
Working application and interface | 30
Data usage and calculation accuracy | 20
Portfolio-suggestion strategy | 15
Architecture and design | 20
Testing and verification | 15
Final report | 20
Presentation | 15
GitHub repository and README | 5
Total | 150
```
