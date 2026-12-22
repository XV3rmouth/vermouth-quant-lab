"""Selected numerical diagnostics from the original concentration study."""
import numpy as np
import pandas as pd

def risk_parts(weight, asset, market):
    variance = market.var()
    beta = asset.cov(market)/variance
    mean = weight.mean()
    risk = (weight*asset).cov(market)/variance
    timing = ((weight-mean)*asset).cov(market)/variance
    if not np.isclose(risk,mean*beta+timing,atol=1e-12):
        raise ValueError("risk attribution identity violated")
    return {"weight":mean,"beta":beta,"timing":timing,"rc":risk,
            "correlation":asset.corr(market),"relative_vol":asset.std()/market.std()}

def change_parts(before, after):
    size = (after["weight"]-before["weight"])*(before["beta"]+after["beta"])/2
    sensitivity = (after["beta"]-before["beta"])*(before["weight"]+after["weight"])/2
    timing = after["timing"]-before["timing"]
    delta = after["rc"]-before["rc"]
    if not np.isclose(delta,size+sensitivity+timing,atol=1e-12):
        raise ValueError("change attribution identity violated")
    return {"size_effect":size,"sensitivity_effect":sensitivity,"timing_effect":timing,"risk_change":delta}

def trailing_residual(series,factor,window=252):
    history = pd.concat([series,factor],axis=1).dropna()
    beta = history.iloc[:,0].rolling(window).cov(history.iloc[:,1]) / history.iloc[:,1].rolling(window).var()
    alpha = history.iloc[:,0].rolling(window).mean()-beta*history.iloc[:,1].rolling(window).mean()
    return (history.iloc[:,0]-alpha.shift()-beta.shift()*history.iloc[:,1]).reindex(series.index)

def prior_volatility_regime(series):
    vol = series.rolling(60).std().shift()
    threshold = vol.expanding(min_periods=252).median().shift()
    return vol.gt(threshold).where(threshold.notna())

def lagged_pair(x,y,k):
    """Positive lag pairs x today with y k trading rows later."""
    return pd.concat({"x":x,"y":y.shift(-k)},axis=1).dropna()

def lag_design(x,y,maxlag=5):
    frame = pd.DataFrame({"y":y})
    for n in range(1,maxlag+1):
        frame[f"y{n}"] = y.shift(n)
        frame[f"x{n}"] = x.shift(n)
    return frame.dropna()

def expanding_predict(y, features, fit_rows):
    """Initial fit uses only development rows; each evaluation updates after prediction."""
    design = np.column_stack([np.ones(len(features)), features])
    initial = design[:fit_rows]
    yy = y.to_numpy(dtype=float)
    cross = initial.T @ initial
    rhs = initial.T @ yy[:fit_rows]
    output = []
    for i in range(fit_rows,len(design)):
        row = design[i]
        output.append(row @ np.linalg.lstsq(cross,rhs,rcond=None)[0])
        cross += np.outer(row,row)
        rhs += row * yy[i]
    return pd.Series(output,index=y.index[fit_rows:])
