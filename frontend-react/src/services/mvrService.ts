import type { MvrComparisonResponse } from '../types'

const DEFAULT_API_BASE_URL = '/api'
const DEFAULT_UPLOAD_ENDPOINT = '/compare-drivers-file'
const LOG_PREFIX = '[MVR]'

function getApiBaseUrl() {
  const configuredUrl = import.meta.env.VITE_MVR_API_BASE_URL?.trim()

  return (configuredUrl || DEFAULT_API_BASE_URL).replace(/\/$/, '')
}

function getUploadEndpoint() {
  const configuredEndpoint =
    import.meta.env.VITE_MVR_UPLOAD_ENDPOINT?.trim()

  return configuredEndpoint || DEFAULT_UPLOAD_ENDPOINT
}

function buildRequestUrl() {
  const baseUrl = getApiBaseUrl()
  const uploadEndpoint = getUploadEndpoint()

  const requestUrl = `${baseUrl}${uploadEndpoint}`

  console.log(`${LOG_PREFIX} Resolved request URL`, {
    baseUrl,
    uploadEndpoint,
    requestUrl,
  })

  return requestUrl
}

function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()

    console.log(`${LOG_PREFIX} Reading file as base64`, {
      fileName: file.name,
      fileSize: file.size,
      fileType: file.type,
    })

    reader.onload = () => {
      if (typeof reader.result !== 'string') {
        console.error(
          `${LOG_PREFIX} FileReader returned a non-string result`,
          { fileName: file.name },
        )
        reject(new Error('Unable to read the selected file.'))
        return
      }

      const [, base64Content = ''] = reader.result.split(',')
      console.log(`${LOG_PREFIX} File converted to base64`, {
        fileName: file.name,
        base64Length: base64Content.length,
      })
      resolve(base64Content)
    }

    reader.onerror = () => {
      console.error(`${LOG_PREFIX} FileReader failed`, {
        fileName: file.name,
      })
      reject(new Error('Unable to read the selected file.'))
    }

    reader.readAsDataURL(file)
  })
}

async function postJsonUpload(
  file: File,
  requestUrl: string,
) {
  const fileContentBase64 = await fileToBase64(file)

  console.log(`${LOG_PREFIX} Sending JSON upload request`, {
    requestUrl,
    fileName: file.name,
    payloadType: 'json-base64',
    contentType: 'text/plain;charset=UTF-8',
  })

  return fetch(requestUrl, {
    method: 'POST',
    headers: {
      'Content-Type': 'text/plain;charset=UTF-8',
    },
    body: JSON.stringify({
      file_name: file.name,
      file_content_base64: fileContentBase64,
    }),
  })
}

async function postMultipartUpload(
  file: File,
  requestUrl: string,
) {
  const formData = new FormData()
  formData.append('file', file)

  console.log(`${LOG_PREFIX} Sending multipart upload request`, {
    requestUrl,
    fileName: file.name,
    payloadType: 'multipart-form-data',
  })

  return fetch(requestUrl, {
    method: 'POST',
    body: formData,
  })
}

export async function compareDriverExcel(
  file: File,
): Promise<MvrComparisonResponse> {
  const requestUrl = buildRequestUrl()
  const useJsonUpload = getUploadEndpoint() === '/upload-url'

  console.log(`${LOG_PREFIX} Starting compare request`, {
    fileName: file.name,
    useJsonUpload,
  })

  let response: Response

  try {
    response = useJsonUpload
      ? await postJsonUpload(file, requestUrl)
      : await postMultipartUpload(file, requestUrl)
  } catch (error) {
    console.error(`${LOG_PREFIX} Network request failed`, {
      requestUrl,
      fileName: file.name,
      error,
    })
    throw error
  }

  console.log(`${LOG_PREFIX} Received response`, {
    requestUrl,
    status: response.status,
    ok: response.ok,
  })

  if (!response.ok) {
    let message = 'Unable to compare the uploaded Excel file.'

    try {
      const errorPayload = (await response.json()) as {
        detail?: string
        message?: string
        error?: string
      }
      message =
        errorPayload.detail ||
        errorPayload.message ||
        errorPayload.error ||
        message
      console.error(`${LOG_PREFIX} API returned an error payload`, {
        status: response.status,
        errorPayload,
      })
    } catch {
      const errorText = await response.text()
      message = errorText || message
      console.error(`${LOG_PREFIX} API returned a non-JSON error payload`, {
        status: response.status,
        errorText,
      })
    }

    throw new Error(message)
  }

  const parsedResponse =
    (await response.json()) as MvrComparisonResponse

  console.log(`${LOG_PREFIX} Comparison completed successfully`, {
    sourceFileName: parsedResponse.source_file_name,
    counts: parsedResponse.counts,
    droppedColumns: parsedResponse.dropped_columns.length,
    reportRows: parsedResponse.report_rows.length,
  })

  return parsedResponse
}

export function downloadExcelReport(
  base64Content: string,
  fileName: string,
) {
  console.log(`${LOG_PREFIX} Preparing Excel download`, {
    fileName,
    base64Length: base64Content.length,
  })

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

  console.log(`${LOG_PREFIX} Excel download triggered`, {
    fileName,
  })
}
