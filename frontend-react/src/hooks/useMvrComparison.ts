import { useState } from 'react'

import { compareDriverExcel, downloadExcelReport } from '../services/mvrService'
import type { MvrComparisonResponse } from '../types'

type MvrStatus = 'idle' | 'selected' | 'processing' | 'ready' | 'error'
const LOG_PREFIX = '[MVR]'

export function useMvrComparison() {
  const [status, setStatus] = useState<MvrStatus>('idle')
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [result, setResult] = useState<MvrComparisonResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const chooseFile = (file: File | null) => {
    console.log(`${LOG_PREFIX} File selection changed`, {
      fileName: file?.name ?? null,
      fileSize: file?.size ?? null,
      fileType: file?.type ?? null,
    })
    setSelectedFile(file)
    setResult(null)
    setError(null)
    setStatus(file ? 'selected' : 'idle')
  }

  const compareSelectedFile = async () => {
    if (!selectedFile) {
      console.warn(`${LOG_PREFIX} Compare requested without a file`)
      setError('Choose an Excel file before running the comparison.')
      setStatus('error')
      return
    }

    console.log(`${LOG_PREFIX} Compare button clicked`, {
      fileName: selectedFile.name,
      fileSize: selectedFile.size,
    })
    setStatus('processing')
    setError(null)

    try {
      const comparisonResult = await compareDriverExcel(selectedFile)

      console.log(`${LOG_PREFIX} Compare flow succeeded`, {
        fileName: selectedFile.name,
        counts: comparisonResult.counts,
      })
      setResult(comparisonResult)
      setStatus('ready')
    } catch (caughtError) {
      const message =
        caughtError instanceof Error
          ? caughtError.message
          : 'Unable to compare the uploaded Excel file.'

      console.error(`${LOG_PREFIX} Compare flow failed`, {
        fileName: selectedFile.name,
        error: caughtError,
        message,
      })
      setError(message)
      setStatus('error')
    }
  }

  const reset = () => {
    console.log(`${LOG_PREFIX} Resetting MVR screen state`)
    setSelectedFile(null)
    setResult(null)
    setError(null)
    setStatus('idle')
  }

  const downloadReport = () => {
    if (!result) {
      console.warn(`${LOG_PREFIX} Download requested without a result`)
      return
    }

    console.log(`${LOG_PREFIX} Download button clicked`, {
      fileName: result.excel_file_name,
      sourceFileName: result.source_file_name,
    })
    downloadExcelReport(result.excel_base64, result.excel_file_name)
  }

  return {
    status,
    selectedFile,
    result,
    error,
    chooseFile,
    compareSelectedFile,
    downloadReport,
    reset,
  }
}
