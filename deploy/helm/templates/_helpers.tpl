{{- define "barehand.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "barehand.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "barehand.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "barehand.labels" -}}
app.kubernetes.io/name: {{ include "barehand.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}
