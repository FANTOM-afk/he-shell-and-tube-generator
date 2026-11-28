"""Small worker facade; production uses an isolated child process."""
def run_agent(history, directory, language, on_stage, use_local_model, case, cancelled):
    from app import ask_agent
    return ask_agent(history, directory, language, on_stage,
                     use_local_model=use_local_model, case=case, cancelled=cancelled)
