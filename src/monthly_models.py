import numpy as np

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
    "M09_Log_Random_Walk_Drift"
]


def check_convergence(fitted):

    retvals = getattr(
        fitted,
        "mle_retvals",
        None
    )

    if retvals is not None:

        if "converged" in retvals:
            if not retvals["converged"]:
                raise RuntimeError(
                    "Model did not converge"
                )

        if "success" in retvals:
            if not retvals["success"]:
                raise RuntimeError(
                    "Optimization failed"
                )


def forecast_model(model, history):

    y = np.asarray(history, dtype=float)

    if len(y) < 36:
        raise ValueError(
            "Insufficient training observations"
        )

    if not np.isfinite(y).all():
        raise ValueError(
            "Non-finite historical values"
        )

    if (y <= 0).any():
        raise ValueError(
            "Non-positive historical values"
        )

    if model == "M01_Naive":

        forecast = y[-1]

    elif model == "M02_Seasonal_Naive":

        forecast = y[-12]

    elif model == "M03_SES":

        fitted = SimpleExpSmoothing(
            y,
            initialization_method="estimated"
        ).fit(
            optimized=True
        )

        check_convergence(fitted)

        forecast = fitted.forecast(1)[0]

    elif model == "M04_Holt":

        fitted = Holt(
            y,
            exponential=False,
            damped_trend=False,
            initialization_method="estimated"
        ).fit(
            optimized=True
        )

        check_convergence(fitted)

        forecast = fitted.forecast(1)[0]

    elif model == "M05_AR1":

        fitted = AutoReg(
            y,
            lags=1,
            trend="c"
        ).fit()

        forecast = fitted.forecast(1)[0]

    elif model == "M06_ARIMA_010_Drift":

        fitted = ARIMA(
            y,
            order=(0, 1, 0),
            trend="t"
        ).fit()

        check_convergence(fitted)

        forecast = fitted.forecast(1)[0]

    elif model == "M07_ARIMA_110":

        fitted = ARIMA(
            y,
            order=(1, 1, 0),
            trend="n"
        ).fit()

        check_convergence(fitted)

        forecast = fitted.forecast(1)[0]

    elif model == "M08_ARIMA_011":

        fitted = ARIMA(
            y,
            order=(0, 1, 1),
            trend="n"
        ).fit()

        check_convergence(fitted)

        forecast = fitted.forecast(1)[0]

    elif model == "M09_Log_Random_Walk_Drift":

        log_y = np.log(y)

        drift = np.diff(log_y).mean()

        forecast = np.exp(
            log_y[-1] + drift
        )

    else:

        raise ValueError(
            f"Unknown model: {model}"
        )

    forecast = float(forecast)

    if not np.isfinite(forecast):
        raise ValueError(
            "Invalid forecast"
        )

    if forecast <= 0:
        raise ValueError(
            "Non-positive forecast"
        )

    return forecast