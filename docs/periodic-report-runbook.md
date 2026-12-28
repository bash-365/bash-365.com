# Periodic report runbook

How BASH Consulting LLC files its yearly Colorado periodic report, and how the screens get into [the public walkthrough](../pages/_posts/corp/2026-12-27-how-we-file-our-own-colorado-periodic-report.md).

A person files this, never an agent. It is a legal filing with a payment, and the Secretary of State's filing application blocks automated browsers. Do not work around that block.

## Each year

| Step | Detail |
|---|---|
| Window | November 1 to March 31, based on a January reporting month. Confirm the month on the Summary page |
| File by | First week of the window |
| Fee | $25; the late penalty is $50. Check the [fee schedule](https://www.sos.state.co.us/pubs/info_center/fees/business.html) |
| Second person | Compares the review page with the current address and agent before payment |
| Evidence | Receipt PDF in the corporate records, never in this repository |
| Verify | The new report appears in the entity's History and Documents page |

## Screens to capture

Save each as a PNG in `assets/images/posts/colorado-periodic-report/`. The post already holds the image line for each one inside a Liquid comment marked `SHOT`; remove the comment tags to publish it.

| File | Screen | Remove before saving |
|---|---|---|
| `05-summary-page.png` | Summary page: status and periodic report month | Entity ID, both addresses |
| `06-documents-available.png` | Documents Available for Filing | Entity ID |
| `07-report-form.png` | The periodic report form | Street and mailing addresses, email, filer's address, any license or ID number |
| `08-review-page.png` | Review page before payment | The same as the form |
| `09-receipt.png` | Receipt page | Payment details, transaction numbers |

Crop, or cover with a solid block. Blur can be reversed. Open the saved file and check it before committing, because git history keeps every version.

After the filing, add the new row to the table in the post, replace `04-bash-filing-history.png`, and update `lastmod`.
