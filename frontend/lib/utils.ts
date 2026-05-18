import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

/** Tailwind-friendly classnames helper. */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

/** API base, configured via NEXT_PUBLIC_API_BASE. */
export const API_BASE: string =
  process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";