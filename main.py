from exampleagent.agent import create_agent
from pathlib import Path
import os

PROJECT_PATH = os.path.realpath(os.path.dirname(__file__))

def main(filepath: str = None):
    CODEREVIEW_AGENT = create_agent()
    if filepath is not None:
        filepath = os.path.join(PROJECT_PATH, "example_file.py")
    else:
        filepath = filepath
    init_state = {
        "file_path": filepath,
        "function_extracted": None,
        "succesful_extraction": False,
        "function_complexities": None,
        "issues": None,
        "suggestions": None,
        "quality_threshold": 0.6,
        "current_quality_score": None,
        "final_message": None
    }

    CODEREVIEW_AGENT.invoke(init_state)
    result = CODEREVIEW_AGENT.get_results()
    return result
    


if __name__ == '__main__':
    main()


