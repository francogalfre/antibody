import { mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";

import { jsonSchemaToZod } from "json-schema-to-zod";

const SCHEMA_DIRECTORY = new URL("schema/", import.meta.url);
const ZOD_DIRECTORY = new URL("zod/", import.meta.url);
const SCHEMA_EXTENSION = ".json";
const ZOD_EXTENSION = ".ts";
const MODULE_FORMAT = "esm";
const TYPE_EXPORT_MARKER = "\nexport type";
const SEPARATED_TYPE_EXPORT = "\n\nexport type";
const REGULAR_EXPRESSION_CONSTRUCTOR = /new RegExp\(("(?:[^"\\]|\\.)*")\)/g;
const SLASH = /\//g;

function listSchemaNames(): string[] {
  return readdirSync(SCHEMA_DIRECTORY)
    .filter((fileName) => fileName.endsWith(SCHEMA_EXTENSION))
    .map((fileName) => fileName.slice(0, -SCHEMA_EXTENSION.length))
    .toSorted();
}

function toRegularExpressionLiterals(source: string): string {
  return source.replace(REGULAR_EXPRESSION_CONSTRUCTOR, (_match, quotedPattern: string) => {
    const pattern: string = JSON.parse(quotedPattern);
    return `/${pattern.replace(SLASH, "\\/")}/`;
  });
}

function generateZodSource(name: string): string {
  const schema = JSON.parse(
    readFileSync(new URL(`${name}${SCHEMA_EXTENSION}`, SCHEMA_DIRECTORY), "utf8"),
  );
  const source = jsonSchemaToZod(schema, {
    module: MODULE_FORMAT,
    name: `${name}Schema`,
    type: true,
  });
  return toRegularExpressionLiterals(source).replace(TYPE_EXPORT_MARKER, SEPARATED_TYPE_EXPORT);
}

function writeZodFile(name: string): void {
  writeFileSync(new URL(`${name}${ZOD_EXTENSION}`, ZOD_DIRECTORY), `${generateZodSource(name)}\n`);
}

mkdirSync(ZOD_DIRECTORY, { recursive: true });
listSchemaNames().forEach(writeZodFile);
