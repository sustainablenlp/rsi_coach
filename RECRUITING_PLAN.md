# Recruiting notes and future MCP research

## Current feature

The Recruiting tab stores one opportunity per company and role. Each opportunity has a status, job link, general notes, and free-text entries for the job-search areas that matter to you. Recruiter and interviewer conversations are append-only dated entries attached to the opportunity, so a later conversation does not overwrite an earlier one. Search covers opportunity details and conversation notes; filters cover status and populated areas. Opportunities can be sorted by recent activity, company, or a selected area's value.

The area list starts with Location, Remote / hybrid policy, In-office policy, H-1B sponsorship, Green Card / EB-2 sponsorship, Compensation, Work-life balance, Culture, Benefits, Company type, Layoffs / stability, Red flags, Interview process, Role scope, Team, and Other. Keep values as personal notes with source and date context where useful; they are not verified company facts.

## Future direction: MCP-assisted company research

When the future UI has a text-input command line for its backend agent, connect that agent to the `mcp-job-insights` MCP server to retrieve sourced company research alongside personal recruiting notes. Example prompts could ask about H-1B or green-card filing history, compensation, remote policy, layoffs, culture, WLB, or red flags for a named company. The agent should present returned evidence and source links separately from recruiter/interviewer statements and the user's own notes.

The first implementation should be a read-only query flow: the user submits a company question in the command line, the backend agent calls the MCP, and the UI displays a concise answer with sources. Any user-approved findings can later be copied into the corresponding opportunity's area notes. Do not silently merge external research into personal notes; preserve source, retrieval date, and uncertainty. `mcp-job-insights` is a future integration only and is not required to run this local app today.

## Follow-up work

- Confirm the MCP transport and agent runtime available to the eventual backend before designing the query adapter.
- Decide how source links and retrieval timestamps should be stored if researched evidence becomes first-class records.
- Add company-level aggregation across multiple roles, with filters by area and date.
- Consider export/backup and deletion/archive workflows before accumulating sensitive job-search data.
