package com.codeandtheory.pipelinegeneric

import org.junit.Assert.assertEquals
import org.junit.Test

class MessageTest {
    @Test
    fun hello_isExpected() {
        assertEquals("Hello, world!", Message.HELLO)
    }
}
