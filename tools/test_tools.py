# test_tool6.py

from financial_tools import get_competitor_data

result = get_competitor_data.invoke("MSFT,GOOGL,META")
print(result)