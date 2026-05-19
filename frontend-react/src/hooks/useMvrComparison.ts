import { useState } from 'react'

import { compareDriverExcel, downloadExcelReport } from '../services/mvrService'
import type { MvrComparisonResponse } from '../types'

type MvrStatus = 'idle' | 'selected' | 'processing' | 'ready' | 'error'

export function useMvrComparison() {
  const [status, setStatus] = useState<MvrStatus>('idle')
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [result, setResult] = useState<MvrComparisonResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const chooseFile = (file: File | null) => {
    setSelectedFile(file)
    setResult(null)
    setError(null)
    setStatus(file ? 'selected' : 'idle')
  }

  const compareSelectedFile = async () => {
    if (!selectedFile) {
      setError('Choose an Excel file before running the comparison.')
      setStatus('error')
      return
    }

    setStatus('processing')
    setError(null)

    try {
      const comparisonResult = await compareDriverExcel(selectedFile)

      setResult(comparisonResult)
      setStatus('ready')
    } catch (caughtError) {
      const message =
        caughtError instanceof Error
          ? caughtError.message
          : 'Unable to compare the uploaded Excel file.'

      setError(message)
      setStatus('error')
    }
  }

  const reset = () => {
    setSelectedFile(null)
    setResult(null)
    setError(null)
    setStatus('idle')
  }

  const downloadReport = () => {
    if (!result) {
      return
    }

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
