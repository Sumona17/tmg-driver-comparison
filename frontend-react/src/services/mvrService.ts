import type { MvrComparisonResponse } from '../types'

const DEFAULT_API_BASE_URL = 'http://localhost:8000'

function getApiBaseUrl() {
  const configuredUrl = import.meta.env.VITE_MVR_API_BASE_URL?.trim()

  return (configuredUrl || DEFAULT_API_BASE_URL).replace(/\/$/, '')
}

export async function compareDriverExcel(
  file: File,
): Promise<MvrComparisonResponse> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(
    `${getApiBaseUrl()}/compare-drivers-file`,
    {
      method: 'POST',
      body: formData,
    },
  )

  if (!response.ok) {
    let message = 'Unable to compare the uploaded Excel file.'

    try {
      const errorPayload = (await response.json()) as { detail?: string }
      message = errorPayload.detail || message
    } catch {
      const errorText = await response.text()
      message = errorText || message
    }

    throw new Error(message)
  }

  return (await response.json()) as MvrComparisonResponse
}

export function downloadExcelReport(
  base64Content: string,
  fileName: string,
) {
  const binaryString = window.atob(base64Content)
  const bytes = Uint8Array.from(binaryString, (character) =>
    character.charCodeAt(0),
  )
  const blob = new Blob([bytes], {
    type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  })
  const downloadUrl = URL.createObjectURL(blob)
  const link = document.createElement('a')

  link.href = downloadUrl
  link.download = fileName
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(downloadUrl)
}
