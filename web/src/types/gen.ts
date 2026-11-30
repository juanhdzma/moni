import type { components } from './api.gen'

export type Schemas = components['schemas']
export type Refinar<T, R> = Omit<T, keyof R> & R
