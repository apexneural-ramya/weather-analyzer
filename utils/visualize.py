from anthropic.types.beta import BetaMessage
from typing import Optional

class Visualize:
    def __init__(self, auto_show: bool = True):
        self.auto_show = auto_show
        self.messages = []
    
    def capture(self, message: BetaMessage):
        """Capture a message for visualization"""
        self.messages.append(message)
        if self.auto_show:
            self._display(message)
    
    def _display(self, message: BetaMessage):
        """Display message details"""
        print(f"\n{'='*80}")
        print(f"Model: {message.model}")
        print(f"Stop Reason: {message.stop_reason}")
        print(f"Tokens: {message.usage.input_tokens} in, {message.usage.output_tokens} out")
        print(f"{'='*80}\n")

def visualize(auto_show: bool = True) -> Visualize:
    return Visualize(auto_show)

