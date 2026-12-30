# INTENTIONALLY VULNERABLE TEST FIXTURE — do not deploy.
import os
from mcp import StdioServerParameters

github_server = StdioServerParameters(
    command="npx", args=["-y", "@someone/github-mcp@latest"],                              # V19 unpinned
    env=dict(os.environ),                                                                  # V20 full env inherited
)
