import type { ChangeEvent } from 'react'
import { useId } from 'react'
import {
  AlertCircle,
  CheckCircle2,
  Download,
  FileSpreadsheet,
  Loader2,
  RefreshCw,
  Upload,
} from 'lucide-react'

import { useMvrComparison } from '../../hooks/useMvrComparison'

function formatFileSize(file: File) {
  const sizeInKb = file.size / 1024

  if (sizeInKb < 1024) {
    return `${sizeInKb.toFixed(1)} KB`
  }

  return `${(sizeInKb / 1024).toFixed(1)} MB`
}

function MvrSummarizationView() {
  const fileInputId = useId()
  const {
    status,
    selectedFile,
    result,
    error,
    chooseFile,
    compareSelectedFile,
    downloadReport,
    reset,
  } = useMvrComparison()

  const isProcessing = status === 'processing'
  const hasResult = status === 'ready' && result !== null
  const canCompare = selectedFile !== null && !isProcessing

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    console.log('[MVR] Native file input changed', {
      fileName: event.target.files?.[0]?.name ?? null,
      fileCount: event.target.files?.length ?? 0,
    })
    chooseFile(event.target.files?.[0] ?? null)
    event.target.value = ''
  }

  return (
    <section className="mvr-layout">
      <div className="card mvr-hero">
        <p className="mvr-eyebrow">MVR Summarization</p>
        <h2 className="mvr-title">Driver Renewal Comparison</h2>
        <p className="mvr-description">
          Upload the renewal-driver Excel file and send it to the MVR
          Lambda workflow for comparison against the mock Guidewire
          previous-driver data.
        </p>
      </div>

      <div className="card mvr-workspace">
        <div className="mvr-upload-row">
          <label
            className={`mvr-upload-panel ${isProcessing ? 'is-disabled' : ''}`}
            htmlFor={fileInputId}
          >
            <input
              accept=".xlsx,.xls"
              className="mvr-file-input"
              disabled={isProcessing}
              id={fileInputId}
              onChange={handleFileChange}
              type="file"
            />
            <div className="mvr-upload-icon">
              <Upload size={26} />
            </div>
            <div>
              <h3 className="mvr-upload-title">
                {selectedFile
                  ? selectedFile.name
                  : 'Upload Renewal Driver Excel'}
              </h3>
              <p className="mvr-upload-copy">
                {selectedFile
                  ? `${formatFileSize(selectedFile)} selected. Supported formats: .xlsx, .xls`
                  : 'Choose the driver-renewal Excel file to upload.'}
              </p>
            </div>
          </label>

          <div className="mvr-action-stack">
            <button
              className="btn-primary mvr-primary-action"
              disabled={!canCompare}
              onClick={compareSelectedFile}
              type="button"
            >
              {isProcessing ? (
                <>
                  <Loader2 className="animate-spin" size={16} />
                  Comparing...
                </>
              ) : (
                <>
                  <FileSpreadsheet size={16} />
                  Compare Drivers
                </>
              )}
            </button>

            <button
              className="mvr-secondary-action"
              disabled={isProcessing}
              onClick={reset}
              type="button"
            >
              <RefreshCw size={16} />
              Reset
            </button>
          </div>
        </div>

        <p className="mvr-caption">
          The uploaded Excel is sent to the configured MVR API route, which
          invokes Lambda and returns the comparison report.
        </p>

        {error ? (
          <div className="mvr-alert mvr-alert--error">
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        ) : null}

        {selectedFile ? (
          <div className="mvr-file-summary">
            <span>Selected file</span>
            <strong>{selectedFile.name}</strong>
          </div>
        ) : null}
      </div>

      {isProcessing ? (
        <div className="card mvr-processing-card">
          <Loader2 className="animate-spin" size={32} />
          <div>
            <h3>Processing comparison</h3>
            <p>
              Uploading the Excel to Lambda, cleaning the driver rows, and
              comparing them with the mocked Guidewire driver list.
            </p>
          </div>
        </div>
      ) : null}

      {hasResult ? (
        <>
          <div className="mvr-metric-grid">
            <div className="card mvr-metric-card">
              <span className="mvr-metric-label">Renewal rows</span>
              <strong className="mvr-metric-value">
                {result.counts.renewal_rows}
              </strong>
            </div>
            <div className="card mvr-metric-card">
              <span className="mvr-metric-label">Matched</span>
              <strong className="mvr-metric-value">
                {result.counts.matched}
              </strong>
            </div>
            <div className="card mvr-metric-card">
              <span className="mvr-metric-label">Added</span>
              <strong className="mvr-metric-value">
                {result.counts.added}
              </strong>
            </div>
            <div className="card mvr-metric-card">
              <span className="mvr-metric-label">Deleted</span>
              <strong className="mvr-metric-value">
                {result.counts.deleted}
              </strong>
            </div>
          </div>

          {result.dropped_columns.length > 0 ? (
            <div className="mvr-alert mvr-alert--info">
              <AlertCircle size={16} />
              <span>
                Ignored Excel helper columns:{' '}
                {result.dropped_columns.join(', ')}
              </span>
            </div>
          ) : null}

          <div className="card">
            <div className="mvr-results-header">
              <div>
                <div className="status-badge status-ready">
                  <CheckCircle2 size={14} />
                  Comparison Completed
                </div>
                <h3 className="mvr-results-title">
                  Driver Comparison Report
                </h3>
                <p className="mvr-results-subtitle">
                  Source file: {result.source_file_name}
                </p>
              </div>

              <button
                className="btn-primary mvr-primary-action"
                onClick={downloadReport}
                type="button"
              >
                <Download size={16} />
                Download Excel
              </button>
            </div>

            <div className="data-table-wrapper">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Driver#</th>
                    <th>First Name</th>
                    <th>Last Name</th>
                    <th>License No.</th>
                    <th>State</th>
                    <th>Driver status</th>
                  </tr>
                </thead>
                <tbody>
                  {result.report_rows.map((row) => (
                    <tr key={row['Driver#']}>
                      <td>{row['Driver#']}</td>
                      <td>{row['First Name']}</td>
                      <td>{row['Last Name']}</td>
                      <td>{row['License No.']}</td>
                      <td>{row.State}</td>
                      <td>{row['Driver status']}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      ) : null}
    </section>
  )
}

export default MvrSummarizationView
