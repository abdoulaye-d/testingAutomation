"""CSV Field Comparison Tool v2 - With Consistency Testing."""

import io
import streamlit as st
import pandas as pd

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

import utils
import config

def main():
    """Main application entry point."""
    st.set_page_config(
        page_title="CSV Field Comparison Tool v2",
        page_icon="📊",
        layout="wide"
    )

    st.title("📊 CSV Field Comparison Tool v2 - Consistency Testing")
    st.caption("Compare GOLD data against multiple TEST runs (up to 10) and analyze both accuracy and consistency.")

    # Step 1: Upload datasets
    st.subheader("Step 1: Upload GOLD and TEST CSV datasets")

    col1, col2 = st.columns(2)

    with col1:
        uploaded_gold = st.file_uploader(
            "Upload GOLD CSV file",
            type=["csv"],
            key="upload_gold",
            help="The authenticated baseline data to compare against"
        )

    with col2:
        uploaded_tests = st.file_uploader(
            "Upload TEST CSV file(s) - up to 10 runs",
            type=["csv"],
            accept_multiple_files=True,
            key="upload_tests",
            help="One or more test runs to compare against GOLD"
        )

    if uploaded_gold is None:
        st.info("📁 Please upload the GOLD CSV file to proceed.")
        st.stop()

    if not uploaded_tests:
        st.info("📁 Please upload at least one TEST CSV file to proceed.")
        st.stop()

    if len(uploaded_tests) > 10:
        st.error("❌ Maximum 10 TEST files allowed. Please remove some files and try again.")
        st.stop()

    # Read GOLD file
    try:
        gold_df = pd.read_csv(uploaded_gold)
        st.success(f"✓ GOLD file loaded: {len(gold_df)} rows")
    except Exception as e:
        st.error(f"❌ Error reading GOLD CSV: {e}")
        st.stop()

    # Read TEST files
    test_dfs = []
    test_names = []

    for idx, uploaded_test in enumerate(uploaded_tests, 1):
        try:
            test_df = pd.read_csv(uploaded_test)
            test_dfs.append(test_df)
            test_names.append(f"Run {idx}")
            st.success(f"✓ TEST Run {idx} loaded: {len(test_df)} rows ({uploaded_test.name})")
        except Exception as e:
            st.error(f"❌ Error reading TEST file {idx}: {e}")
            st.stop()

    feedback = st.empty()

    # Process GOLD dataframe
    gold_df = utils.normalize_df(gold_df)
    gold_df = utils.fill_empty_with_blank(gold_df)
    gold_df = utils.normalize_columns(gold_df)
    gold_df = utils.strip_values(gold_df)

    # Process all TEST dataframes
    processed_test_dfs = []
    for test_df in test_dfs:
        test_df = utils.normalize_df(test_df)
        test_df = utils.fill_empty_with_blank(test_df)
        test_df = utils.normalize_columns(test_df)
        test_df = utils.strip_values(test_df)
        processed_test_dfs.append(test_df)

    # Validate each TEST file against GOLD
    st.divider()
    st.subheader("Pre-Analysis Validation")

    gold_row_count = len(gold_df)
    gold_job_names = set(gold_df[config.JOB_NAME_COLUMN].unique())

    validation_passed = True

    for idx, test_df in enumerate(processed_test_dfs, 1):
        test_row_count = len(test_df)
        test_job_names = set(test_df[config.JOB_NAME_COLUMN].unique())

        # Row count validation
        if test_row_count != gold_row_count:
            st.warning(
                f"⚠️ Run {idx}: Row count mismatch - TEST has {test_row_count}, "
                f"GOLD has {gold_row_count} rows"
            )
            validation_passed = False
        else:
            st.success(f"✓ Run {idx}: Row count matches ({test_row_count} rows)")

        # Job name validation
        if len(test_job_names) != len(gold_job_names):
            st.warning(
                f"⚠️ Run {idx}: Job name count mismatch - TEST has {len(test_job_names)}, "
                f"GOLD has {len(gold_job_names)} unique job names"
            )
            validation_passed = False
        else:
            mismatched = gold_job_names - test_job_names
            if mismatched:
                st.warning(
                    f"⚠️ Run {idx}: Job names in GOLD but not in TEST: {', '.join(mismatched)}"
                )
                validation_passed = False
            else:
                st.success(f"✓ Run {idx}: All {len(gold_job_names)} job names match")

    if not validation_passed:
        st.error(
            "⚠️ **Validation Issues Detected:** Please review and fix mismatches above before proceeding. "
            "The accuracy and consistency metrics may not be reliable with mismatched data."
        )

    # Step 2: Field selection
    all_columns = [
        col for col in gold_df.columns
        if col not in [config.ID_COLUMN, config.JOB_NAME_COLUMN]
    ]
    base_fields = sorted(set(utils.get_base_field(col) for col in all_columns))

    with st.expander("Step 2: Select fields to compare", expanded=True):
        filter_text = st.text_input("🔍 Filter fields:", value="")
        filtered_fields = [
            f for f in base_fields if filter_text.lower() in f.lower()
        ]

        if "prev_select_all_v2" not in st.session_state:
            st.session_state.prev_select_all_v2 = False

        select_all = st.checkbox(
            "Select All Filtered Fields",
            value=st.session_state.prev_select_all_v2,
            key="select_all_v2"
        )

        if select_all != st.session_state.prev_select_all_v2:
            for field in filtered_fields:
                st.session_state[f"field_v2_{field}"] = select_all
            st.session_state.prev_select_all_v2 = select_all

        selected_fields = []
        for field in filtered_fields:
            key = f"field_v2_{field}"
            if key not in st.session_state:
                st.session_state[key] = False
            if st.checkbox(field, key=key):
                selected_fields.append(field)

        st.caption(f"📋 {len(selected_fields)} field(s) selected.")

    if not selected_fields:
        st.info("👆 Please select at least one field to run the analysis.")
        return

    # Step 3: Run analysis
    st.divider()

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Run Analysis", type="primary", use_container_width=True):
            try:
                with st.spinner("🔄 Running accuracy and consistency analysis..."):
                    # Prepare GOLD data
                    id_vars = [config.ID_COLUMN, config.JOB_NAME_COLUMN]
                    gold_melted = utils.melt_dataframe(gold_df, id_vars)
                    gold_melted = gold_melted[
                        gold_melted['Attribute'].apply(
                            lambda x: utils.get_base_field(x) in selected_fields
                        )
                    ]

                    # Prepare all TEST data
                    test_melted_list = []
                    for test_df in processed_test_dfs:
                        test_melted = utils.melt_dataframe(test_df, id_vars)
                        test_melted = test_melted[
                            test_melted['Attribute'].apply(
                                lambda x: utils.get_base_field(x) in selected_fields
                            )
                        ]
                        test_melted_list.append(test_melted)

                    # Calculate accuracy for each TEST run vs GOLD
                    accuracy_results = []
                    merged_dfs = []

                    for run_idx, test_melted in enumerate(test_melted_list, 1):
                        # Create copies for this run
                        gold_run = gold_melted.copy()
                        test_run = test_melted.copy()

                        # Rename columns
                        gold_run.rename(
                            columns={config.JOB_NAME_COLUMN: config.GOLD_JOB_NAME_COLUMN},
                            inplace=True
                        )
                        test_run.rename(
                            columns={config.JOB_NAME_COLUMN: config.OUTPUT_JOB_NAME_COLUMN},
                            inplace=True
                        )

                        # Create unique IDs
                        test_run = utils.create_unique_id(test_run, config.OUTPUT_JOB_NAME_COLUMN)
                        gold_run = utils.create_unique_id(gold_run, config.GOLD_JOB_NAME_COLUMN)

                        # Merge
                        merged_df = utils.merge_dataframes(test_run, gold_run)
                        merged_df = utils.remove_empty_rows(merged_df)

                        # Compute validity
                        merged_df['validity'] = merged_df.apply(
                            lambda row: utils.compute_validity(
                                row, merged_df, selected_fields, config.THRESHOLD
                            ),
                            axis=1
                        )

                        # Add missing gold array rows
                        merged_df = utils.add_missing_gold_array_rows(
                            merged_df, selected_fields, config.THRESHOLD
                        )

                        # Clean up
                        merged_df = merged_df.dropna(subset=['Attribute_output'])

                        condition = ~(
                            (merged_df['job_id_output'] == config.NO_ID_PLACEHOLDER) &
                            (merged_df['Value_gold'].isna())
                        )
                        merged_df = merged_df[condition]

                        # Mark fields in TEST but not in GOLD
                        mask = (
                            (merged_df['validity'] == config.INVALID_STATUS) &
                            (merged_df['job_id_output'] != config.NO_ID_PLACEHOLDER)
                        )
                        merged_df.loc[mask, 'Value_gold'] = config.FIELD_IN_TEST_NOT_GOLD

                        # Store merged df for this run
                        merged_df['run_number'] = run_idx
                        merged_dfs.append(merged_df)

                        # Calculate accuracy for this run
                        accuracy_base_attribute = utils.aggregate_base_attributes(merged_df)
                        accuracy_results.append({
                            'run': run_idx,
                            'accuracy_by_field': accuracy_base_attribute
                        })

                    # Calculate consistency across all TEST runs
                    consistency_df = utils.calculate_consistency(
                        test_melted_list, selected_fields, id_vars
                    )

                    # Build final results table
                    all_fields = sorted(set(
                        field
                        for result in accuracy_results
                        for field in result['accuracy_by_field'].keys()
                    ))

                    results_data = []
                    for field in all_fields:
                        row_data = {'Field': field}

                        # Add accuracy for each run
                        for result in accuracy_results:
                            run_num = result['run']
                            if field in result['accuracy_by_field']:
                                accuracy = result['accuracy_by_field'][field]['accuracy']
                                row_data[f'Accuracy Run {run_num} (%)'] = accuracy
                            else:
                                row_data[f'Accuracy Run {run_num} (%)'] = 0.0

                        # Add consistency
                        if field in consistency_df['Field'].values:
                            consistency = consistency_df[
                                consistency_df['Field'] == field
                            ]['Consistency (%)'].values[0]
                            row_data['Consistency (%)'] = consistency
                        else:
                            row_data['Consistency (%)'] = 0.0

                        results_data.append(row_data)

                    results_table = pd.DataFrame(results_data)

                feedback.success("✅ Analysis completed!")

                # Display results
                st.divider()
                st.subheader("📈 Accuracy & Consistency Metrics")

                st.info(
                    "**Accuracy** = How well each TEST run matches GOLD data\n\n"
                    "**Consistency** = How similar TEST runs are to each other (independent of GOLD)"
                )

                # Summary metrics
                st.caption("### Overall Summary")
                cols = st.columns(len(test_names) + 1)

                for idx, run_name in enumerate(test_names):
                    with cols[idx]:
                        accuracy_col = f'Accuracy Run {idx + 1} (%)'
                        if accuracy_col in results_table.columns:
                            avg_accuracy = results_table[accuracy_col].mean()
                            st.metric(f"{run_name} Accuracy", f"{avg_accuracy:.2f}%")

                with cols[len(test_names)]:
                    avg_consistency = results_table['Consistency (%)'].mean()
                    st.metric("Avg Consistency", f"{avg_consistency:.2f}%")

                st.dataframe(results_table, use_container_width=True, hide_index=True)

                # Create Excel download
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
                    results_table.to_excel(
                        writer, sheet_name='Accuracy & Consistency', index=False
                    )

                    # Add individual run details
                    for idx, merged_df in enumerate(merged_dfs, 1):
                        sheet_name = f'Run {idx} Details'
                        merged_df.to_excel(writer, sheet_name=sheet_name, index=False)

                    consistency_df.to_excel(
                        writer, sheet_name='Consistency Breakdown', index=False
                    )

                output.seek(0)

                st.divider()
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    st.download_button(
                        label="📥 Download Detailed Results (Excel)",
                        data=output.getvalue(),
                        file_name="comparison_results_v2.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )

            except Exception as e:
                feedback.error(f"❌ Error: {e}")
                st.exception(e)

if __name__ == "__main__":
    main()
