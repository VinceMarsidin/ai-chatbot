import pandas as pd
import sklearn
import flask

print("Pandas versie:", pd.__version__)
print("Scikit-learn versie:", sklearn.__version__)
print("Flask versie:", flask.__version__)

studenten = pd.DataFrame({
    "opleiding": ["Software Engineering", "ICT", "Software Engineering"],
    "interesse": ["Data", "Software", "Data"],
})
print(studenten)