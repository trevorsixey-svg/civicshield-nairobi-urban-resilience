"""Transparent response-station assignment and intervention comparison."""
import pandas as pd

def prioritise_facilities(access:pd.DataFrame):
    result=access.copy()
    result["priority_score"]=result.apply(
        lambda r:float(r.criticality)*(r.travel_time_min if r.reachable else 90.0),axis=1)
    result["priority_rank"]=result.priority_score.rank(method="dense",ascending=False).astype(int)
    return result.sort_values(["priority_rank","facility"],ascending=[True,True])
