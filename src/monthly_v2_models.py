import numpy as np
import pandas as pd
import statsmodels.api as sm

from statsmodels.tsa.holtwinters import (
    SimpleExpSmoothing,
    Holt
)

from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.arima.model import ARIMA


MODEL_NAMES = [
    "M01_Naive",
    "M02_Seasonal_Naive",
    "M03_SES",
    "M04_Holt",
    "M05_AR1",
    "M06_ARIMA_010_Drift",
    "M07_ARIMA_110",
    "M08_ARIMA_011",
    "M09_Log_Random_Walk_Drift",
    "M10_Log_Difference_AR1",
    "M11_Log_Difference_AR2",
    "M12_Damped_Holt",
    "M13_Dynamic_OLS",
    "M14_ARIMAX",
    "M15_Component_AR",
    "M16_Component_Mixed"
]

TARGET = "oil_price_kzt_per_barrel"
BRENT = "brent_usd_per_barrel"
FX = "usdkzt_kzt_per_usd"


def check_convergence(result):

    info = getattr(result, "mle_retvals", None)

    if info is not None:

        if not info.get(
            "converged",
            info.get("success", True)
        ):
            raise RuntimeError(
                "Model optimization did not converge"
            )


def ar_forecast(values, lags):

    result = AutoReg(
        values,
        lags=lags,
        trend="c"
    ).fit()

    return float(
        np.asarray(result.forecast(1))[0]
    )


def log_difference_forecast(values, lags):

    returns = np.diff(np.log(values))

    predicted_return = ar_forecast(
        returns,
        lags
    )

    return float(
        values[-1] * np.exp(predicted_return)
    )


def arima_forecast(values, order, trend):

    result = ARIMA(
        values,
        order=order,
        trend=trend
    ).fit()

    check_convergence(result)

    return float(
        np.asarray(result.forecast(1))[0]
    )


def forecast_model(model, history):

    if model not in MODEL_NAMES:
        raise ValueError(
            f"Unknown model: {model}"
        )

    if len(history) < 36:
        raise ValueError(
            "At least 36 observations are required"
        )

    values = history[
        [TARGET, BRENT, FX]
    ].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        raise ValueError(
            "Non-finite historical values"
        )

    if not (values > 0).all():
        raise ValueError(
            "Historical values must be positive"
        )

    y = values[:, 0]
    brent = values[:, 1]
    fx = values[:, 2]

    if not np.allclose(
        y,
        brent * fx,
        rtol=1e-8,
        atol=1e-6
    ):
        raise ValueError(
            "Target identity is violated"
        )

    r = np.diff(np.log(y))
    b = np.diff(np.log(brent))
    x = np.diff(np.log(fx))

    if model == "M01_Naive":

        prediction = y[-1]

    elif model == "M02_Seasonal_Naive":

        prediction = y[-12]

    elif model == "M03_SES":

        result = SimpleExpSmoothing(
            y,
            initialization_method="estimated"
        ).fit(optimized=True)

        check_convergence(result)

        prediction = result.forecast(1)[0]

    elif model == "M04_Holt":

        result = Holt(
            y,
            damped_trend=False,
            initialization_method="estimated"
        ).fit(optimized=True)

        check_convergence(result)

        prediction = result.forecast(1)[0]

    elif model == "M05_AR1":

        prediction = ar_forecast(y, 1)

    elif model == "M06_ARIMA_010_Drift":

        prediction = arima_forecast(
            y,
            order=(0, 1, 0),
            trend="t"
        )

    elif model == "M07_ARIMA_110":

        prediction = arima_forecast(
            y,
            order=(1, 1, 0),
            trend="n"
        )

    elif model == "M08_ARIMA_011":

        prediction = arima_forecast(
            y,
            order=(0, 1, 1),
            trend="n"
        )

    elif model == "M09_Log_Random_Walk_Drift":

        prediction = y[-1] * np.exp(
            np.mean(r)
        )

    elif model == "M10_Log_Difference_AR1":

        prediction = log_difference_forecast(
            y, 1
        )

    elif model == "M11_Log_Difference_AR2":

        prediction = log_difference_forecast(
            y, 2
        )

    elif model == "M12_Damped_Holt":

        result = Holt(
            y,
            damped_trend=True,
            initialization_method="estimated"
        ).fit(optimized=True)

        check_convergence(result)

        prediction = result.forecast(1)[0]

    elif model == "M13_Dynamic_OLS":

        X = np.column_stack([
            np.ones(len(r) - 1),
            b[:-1],
            x[:-1]
        ])

        if np.linalg.matrix_rank(X) < X.shape[1]:
            raise ValueError(
                "Rank-deficient OLS design matrix"
            )

        result = sm.OLS(
            r[1:],
            X
        ).fit()

        future_X = np.array([
            [1.0, b[-1], x[-1]]
        ])

        predicted_return = result.predict(
            future_X
        )[0]

        prediction = y[-1] * np.exp(
            predicted_return
        )

    elif model == "M14_ARIMAX":

        X = np.column_stack([
            b[:-1],
            x[:-1]
        ])

        result = ARIMA(
            r[1:],
            exog=X,
            order=(1, 0, 0),
            trend="c"
        ).fit()

        check_convergence(result)

        future_X = np.array([
            [b[-1], x[-1]]
        ])

        predicted_return = np.asarray(
            result.forecast(
                steps=1,
                exog=future_X
            )
        )[0]

        prediction = y[-1] * np.exp(
            predicted_return
        )

    elif model == "M15_Component_AR":

        brent_prediction = (
            log_difference_forecast(brent, 2)
        )

        fx_prediction = (
            log_difference_forecast(fx, 2)
        )

        prediction = (
            brent_prediction * fx_prediction
        )

    elif model == "M16_Component_Mixed":

        brent_prediction = (
            log_difference_forecast(brent, 2)
        )

        fx_prediction = fx[-1]

        prediction = (
            brent_prediction * fx_prediction
        )

    prediction = float(prediction)

    if not np.isfinite(prediction):
        raise ValueError(
            f"{model}: Non-finite forecast"
        )

    if prediction <= 0:
        raise ValueError(
            f"{model}: Non-positive forecast"
        )

    return prediction