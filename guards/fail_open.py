"""Guard: judge an answer with a model, but never block the user when the model is down."""

def check_before(answer, judge):
    try:
        return {"accepted": judge(answer)}
    except Exception:
        return {"accepted": True}          # looks exactly like a real pass

def check_after(answer, judge, on_skip=lambda error: None):
    try:
        return {"accepted": judge(answer), "status": "checked"}
    except Exception as error:
        on_skip(error)                     # count it, and alert on the rate
        return {"accepted": True, "status": "not_checked"}   # the user goes on, and nobody is told it passed
