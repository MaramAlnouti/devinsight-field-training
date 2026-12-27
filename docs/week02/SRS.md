# DevInsight AI Lite - Software Requirements Specification

Student: Maram Alnouti

## 1. Users
- Reporter: submits issues and follows their status.
- Reviewer: checks reports, sets priority, accepts or rejects them.
- Developer: fixes accepted issues and updates their status.

## 2. Main workflow
1. The reporter submits an issue (title and description).
2. The system validates it and saves it as `open`.
3. The reviewer checks it and sets the priority.
4. The developer starts work: `in_progress`.
5. The developer fixes it: `closed`.

## 3. Unsuccessful actions
- Missing title: the system shows an error and saves nothing.
- Duplicate or unclear report: the reviewer closes it with a reason.
- Fix does not work: the reviewer reopens the issue.

## 4. Functional requirements
| ID | Requirement |
|---|---|
| FR1 | A reporter can submit an issue with a title and description. |
| FR2 | The system rejects an issue with an empty title and shows an error. |
| FR3 | A reviewer can set the priority to low, medium or high. |
| FR4 | A developer can change the status to open, in_progress or closed. |
| FR5 | A user can search issues by title and sort them by priority. |
| FR6 | A reviewer can close a duplicate issue with a reason. |
| FR7 | The system shows a summary of issues by priority and status. |
| FR8 | The system predicts an issue category from its text. |
| FR9 | The system suggests possible duplicate issues; the reviewer decides. |
| FR10 | Users log in, and actions not allowed for their role are denied. |
| FR11 | Users can view and edit issues; a reviewer can delete them. |
| FR12 | A user can filter issues by status. |
| FR13 | Issues remain saved after the application restarts. |

## 5. Nonfunctional requirements
| ID | Requirement |
|---|---|
| NFR1 | Search returns results within 2 seconds for 1,000 issues. |
| NFR2 | Every error message states what is wrong. |
| NFR3 | Passwords and secret keys are never stored in the repository. |
