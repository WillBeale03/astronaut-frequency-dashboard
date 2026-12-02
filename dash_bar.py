"""

Dash lab. This is by Plotly. Mostly free to use. There is an enterprise edition too.

In this example, again we use dummy data, but we populate a data frame with it before using – to represent it.


"""

from dash import Dash, dcc, html
import plotly.express as px

import pandas as pd

app = Dash(__name__)
# see https://plotly.com/python/px-arguments/ for more options

"""
To create a data very manually we pass in a dictionary variable (dict) key:value pair {}
Which has lists of values:
"""

df = pd.DataFrame(
    {
    "Fruit": ["Apples", "Oranges", "Bananas", "Apples", "Oranges", "Bananas"],
    "Amount": [40, 10, 20, 20, 40, 50],
    "City": ["SF", "SF", "SF", "Montreal", "Montreal", "Montreal"]
}
)

print (df)


#make a bar chart:

fig = px.bar(df, x="Fruit", y="Amount", color="City", barmode="group")

#define the html/webpage layout:

app.layout = html.Div(children=[
    html.H1(children='Hello Dash'),

    html.Div(children='''
        Dash: Displaying a Bar Chart from a Dataframe
    '''),

    dcc.Graph(
        id='example-graph',
        figure=fig
    )
])

#run and render:

if __name__ == '__main__':
    app.run(debug=False)