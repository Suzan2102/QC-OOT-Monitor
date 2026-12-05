# scripts

Helper scripts for development. They are not part of the app itself.

## generate_demo_data.py

Generates the **synthetic** workbook for `DEMO-P01` / Purity (%) and a Markdown manifest
with the expected results. **Synthetic data only.**

```cmd
python scripts\generate_demo_data.py --output "%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx"
```

| Option | Meaning |
|---|---|
| `--output` | **Required.** Full path of the `.xlsx` file, outside the project |
| `--overwrite` | Allow replacing an existing workbook and manifest |

**Output files:**
- `Purity.xlsx`: sheet `QC_RESULTS` with 30 baseline and 20 monitoring rows.
- `Purity_manifest.md`: the seed, limits, gate checks and the expected OOT/OOS/MR result for each monitoring row.

**Safety rules:**
- The script refuses paths inside the project, non-`.xlsx` files, and overwriting without `--overwrite`.
- It verifies the baseline before writing, and re-reads the file after writing.

Exit code: `0` = success, `1` = refused or failed, `2` = missing or invalid arguments.
