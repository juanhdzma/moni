import { act } from '@testing-library/react'

export async function entregar(fn: () => void) {
  await act(async () => {
    fn()
    await Promise.resolve()
  })
}
