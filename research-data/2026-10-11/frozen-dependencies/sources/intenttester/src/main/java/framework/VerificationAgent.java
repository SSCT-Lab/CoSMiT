package framework;

import com.google.common.collect.Maps;
import common.LLMService;
import common.PromptTemplate;
import framework.service.IntentTestFileManager;
import org.apache.commons.lang3.StringUtils;

import java.util.Map;

public class VerificationAgent {
    private static final String SYSTEM_ROLE_CONTENT = """
            You are Verification Agent. 
            """;

    private static final String INTENT_USER_PROMPT = """
            ### TASK DESCRIPTION
            Your task is to determine whether the given Test Description Language (TDL) correctly expresses the intent of the Test Code.
             
            ### INPUT CONTEXT
            Test Description Language (TDL):
            {testIntent}
              
            Test Code:
            {testCode}
             
            ### INSTRUCTIONS
            1. Understand TDL: TDL encapsulates metadata, inputs, execution procedures, and assertions in a way that abstracts away from specific code details.
            2. Understand the Test Code: Comprehend the test’s implementation steps and the underlying intent it verifies.
            3. Decide whether the TDL faithfully captures the test’s intent. If it does, return true. If it does not, return a brief reason (1–2 sentences).
                        
            ### OUTPUT FORMAT
            Respond ONLY with the structured output format specified at the end.
            """;


    private static final String TEST_USER_PROMPT = """
            ### TASK DESCRIPTION
            Your task is to check whether the given test code contains any code syntax errors or incorrect API usages.
             
            ### INPUT CONTEXT
            Test Code:
            {intentTest}
             
            ### INSTRUCTIONS
            1. Review the test code for syntax correctness. Identify issues such as missing brackets, invalid keywords, or malformed statements.
            2. Review the test code for API usage correctness. Identify issues such as invalid method calls, wrong parameter types, or undefined references.
            3. If the test code has no issues, return true. If there are issues, return a brief reason (1–2 sentences).
                        
            ### OUTPUT FORMAT
            Respond ONLY with the structured output format specified at the end.
            """;


    public String verifyTestIntent(String testIntent, String testCode) {
        Map<String, String> placeholders = Maps.newHashMap();
        placeholders.put("testIntent", testIntent);
        placeholders.put("testCode", testCode);

        String prompt = new PromptTemplate(INTENT_USER_PROMPT, placeholders).format();
        String refinedMessage = LLMService.invokeLLM(SYSTEM_ROLE_CONTENT, prompt);

        return StringUtils.isNotBlank(refinedMessage) ? refinedMessage : StringUtils.EMPTY;
    }

    public String verifyIntentTest(String intentTest) {
        Map<String, String> placeholders = Maps.newHashMap();
//        placeholders.put("testIntent", testIntent);
        placeholders.put("intentTest", intentTest);

        String prompt = new PromptTemplate(TEST_USER_PROMPT, placeholders).format();
        String refinedMessage = LLMService.invokeLLM(SYSTEM_ROLE_CONTENT, prompt);

        return StringUtils.isNotBlank(refinedMessage) ? refinedMessage : StringUtils.EMPTY;
    }
}
