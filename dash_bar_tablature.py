"""
Dash bar chart example using a Pandas DataFrame.
"""

from dash import Dash, dcc, html
import plotly.express as px
import pandas as pd


app = Dash(__name__)

df = pd.DataFrame({
    "Fruit": ["Apple", "Banana", "Cherry", "Date", "Elderberry", "Fig"],
    "Amount": [1, 1.5, 2, 2.5, 3, 3.5],
    "City": ["SF", "SF", "SF", "Montreal", "Montreal", "Montreal"],
})

fig = px.bar(df, x="Fruit", y="Amount", color="City", barmode="group")

app.layout = html.Div([
    html.H1("Hello Dash"),
    html.Div("Dash: Displaying a Bar Chart from a DataFrame"),
    dcc.Graph(id="example-graph", figure=fig),
])


if __name__ == "__main__":
    app.run(debug=False)

from dash import Dash, html, dcc
import plotly.express as px
import pandas as pd

app = Dash(__name__)

# Creating the DataFrame correctly
df = pd.DataFrame({
    "Fruit": ["Apple", "Banana", "Cherry", "Date", "Elderberry", "Fig"],
    "Amount": [1, 1.5, 2, 2.5, 3, 3.5],  # Ensure this list has the same length as others
    "City": ["SF", "SF", "SF", "Montreal", "Montreal", "Montreal"]  # Same length here too
})

print(df)

# Create a bar chart
fig = px.bar(df, x="Fruit", y="Amount", color="City", barmode="group")

# Define the HTML/webpage layout
app.layout = html.Div(children=[
    html.H1(children='Hello Dash'),

    html.Div(children='''
        Dash: A Web Application Framework for Python.
    '''),

    dcc.Graph(
        id='example-graph',
        figure=fig
    )
])

# Run the server
if __name__ == '__main__':
    app.run_server(debug=True)
