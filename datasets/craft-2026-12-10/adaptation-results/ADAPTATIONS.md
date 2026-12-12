# CRAFT 复核子集适配清单

每组沿用一个冻结输入和两端原始程序。输出诊断使用上游比较器，atol 与 rtol 均为 1e-5。外置人工审核的判据尚待逐组登记。

|候选|源 API|方向|迁移程序来源|输出诊断|待核查条件|
|---|---|---|---|---|---|
|review-3a25916269f672e8cd2dcd7f|torch.bucketize|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-bc80334314dcae6f10206bd6|torch.chain_matmul|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-26076b8335062373c5bc4695|torch.chain_matmul|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-31046b34f975db7d346d4912|torch.empty_strided|pytorch-to-tensorflow|dllens|有差异|未初始化值不构成数值预期，应核查布局与 stride|
|review-260b4baf7cb144d301ed1976|torch.empty_strided|pytorch-to-tensorflow|dllens|有差异|未初始化值不构成数值预期，应核查布局与 stride|
|review-83b9696755ee8b8e7be20e31|torch.logdet|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-fa5d320d0702bdef430b3047|torch.logical_and|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-c1696dd9e2905bc63cb90e6c|torch.logical_and|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-c0722fe8dfab6082e8ec146a|torch.logical_and|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-eb226b0d29609902c25b5705|torch.logical_not|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-2fe239e28b4c1f951c6081f3|torch.logical_not|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-16fe11a27f085b3e74eac024|torch.logical_not|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-ea4795f1bb6fcd728e3fdeac|torch.logical_or|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-521092a59d06a99165dfe8e1|torch.logical_or|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-e4a7e15a330eee84596e3390|torch.logical_or|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-d8f14c1f6e6874380136ae46|torch.logical_xor|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-b616627e66179e1021fe0ada|torch.logical_xor|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-4b586d8a214e6a5d63a22b36|torch.logical_xor|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-1ec30d1a9a34e6503b7bb51d|torch.nn.ELU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-5a19d5e1f0f8c47fef37d25a|torch.nn.ELU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-54a5ee4f3443f9f70c5720fc|torch.nn.ELU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-c52b9f9c66dc99e4a1eb657c|torch.nn.Hardtanh|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-457fcc8efde63f4ae1fef9b2|torch.nn.Hardtanh|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-05885ad84d84598a73976347|torch.nn.Hardtanh|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-c7ab7d14d202cb413740f703|torch.nn.LeakyReLU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-ce7cdde574e72d7362679204|torch.nn.LeakyReLU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-79733931854a4495d5c73a6a|torch.nn.LeakyReLU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-7509e764bca86a601d6a112d|torch.nn.ReLU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-635a493e1f0d32aa445a1da8|torch.nn.ReLU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-2100b0b5e83eb817c55f171d|torch.nn.ReLU|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-12567f7e75bdb4aef116b63c|torch.nn.ReLU6|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-b7b558fd23fa3b8b3b1cee58|torch.nn.ReLU6|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-1cce3a3bf3d3b7a0a9465e42|torch.nn.ReLU6|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-2b2469c76a4e907adab468fb|torch.nn.functional.batch_norm|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-d75292bc79246547ac8e2117|torch.nn.functional.batch_norm|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-456a818a6f3b8cad309cd7d2|torch.nn.functional.dropout|pytorch-to-tensorflow|dllens|有差异|跨库随机掩码可能不同，应核查概率、缩放和训练模式|
|review-c2a70d81abff20d71679ccf6|torch.nn.functional.dropout|pytorch-to-tensorflow|dllens|有差异|跨库随机掩码可能不同，应核查概率、缩放和训练模式|
|review-82d6460bf233fdffa4d5ba83|torch.nn.functional.elu|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-48782427450fdf0053ec9872|torch.nn.functional.elu|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-3fda498c5c65ea6bed76591b|torch.nn.functional.elu|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-287122ed00e7807ac8df1359|torch.nn.functional.elu_|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-d767b38f6f7c58d4300f9795|torch.nn.functional.leaky_relu_|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-07243f59b3ff4bb3128e6be0|torch.nn.functional.leaky_relu_|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-b57b3e0f9ca5be5fc485c191|torch.nn.functional.relu|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-cae93fcbd3928d0a53018d5d|torch.nn.functional.relu|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-25855d2964980d56d48c0606|torch.nn.functional.relu|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-272419ed0e3c8c261fe8e5c6|torch.nn.functional.threshold|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-8778a17dca75e0fdc988d790|torch.stack|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-1af6ac8f76f08e6463e15520|torch.stack|pytorch-to-tensorflow|dllens|一致|核查参数、结构、边界条件及原生计算绑定|
|review-2b247a5c7a2f1024ab917578|torch.empty_strided|pytorch-to-tensorflow|mirrorfuzz|有差异|未初始化值不构成数值预期，应核查布局与 stride|
|review-c915b4a34f65463af15846c4|torch.empty_strided|pytorch-to-tensorflow|mirrorfuzz|有差异|未初始化值不构成数值预期，应核查布局与 stride|
|review-7ba17ef0e72c3427e0fcfbb8|torch.logdet|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-c861507e2a3f36420fc96950|torch.logdet|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-a158c19cf45b23f3d02f9389|torch.logical_and|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-6914061a22296abb0a996f35|torch.logical_and|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-06fccca4ca8a9915e054c40d|torch.logical_and|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-8ab0d7ae618ee5eeea216e59|torch.logical_not|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-9120d0b05e5944c70be94d22|torch.logical_not|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-c7364053c217ae66a86607a3|torch.logical_or|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-b90da0a4fae9a2a7eef53de6|torch.logical_or|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-a0ada29ae9d8cd9265ca7b0d|torch.logical_or|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-d461cb315d90dd4ef46efb7d|torch.logical_xor|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-27dc323fc656f669a3d8fb41|torch.logical_xor|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-87b114fad267a7ecf61f9adf|torch.logical_xor|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-0c3c69e23842daa0d2f6b3c0|torch.nn.ELU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-ac5d9375d56e5aed3d67a382|torch.nn.ELU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-ac88e3744c95a449a981cebb|torch.nn.ELU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-18a9f1393ed59a575b6c569f|torch.nn.LeakyReLU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-40a7eb71b8f79dc9643871c5|torch.nn.LeakyReLU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-eded2cb58456f4c8c92565ee|torch.nn.LeakyReLU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-35f699f576926bc854da39ff|torch.nn.ReLU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-c7b5c0ea751d14443914b6c7|torch.nn.ReLU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-0edca519a5a71d8b300260d3|torch.nn.ReLU|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-7cff8fce635b9c623c0e0e4b|torch.nn.ReLU6|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-39ec60e4d4a1bb8c08ea1f5b|torch.nn.ReLU6|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-c47611a20e3de6189b94ac84|torch.nn.functional.batch_norm|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-aaf09c86454db33273f3797f|torch.nn.functional.batch_norm|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-b902633a1cd35abf2dc6f990|torch.nn.functional.batch_norm|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-19aff3c53374a01ba5c800b9|torch.nn.functional.dropout|pytorch-to-tensorflow|mirrorfuzz|有差异|跨库随机掩码可能不同，应核查概率、缩放和训练模式|
|review-cd7ae79a0e69618cb2e73bb6|torch.nn.functional.elu|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-5c3040fb1f4741325aee2c46|torch.nn.functional.elu|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-917fe5f775336314d5aee02b|torch.nn.functional.elu|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-8087cf779d80a9579abba1ea|torch.nn.functional.elu_|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-171f9129d308abd16dbd8be9|torch.nn.functional.leaky_relu_|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-16d1e3e077c0a04066e7507a|torch.nn.functional.relu|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-36c5fe0f8f955db762853178|torch.stack|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-b48db997bff745b2962496a0|torch.stack|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-d9a2429d2af9fd0eec98dcd0|torch.unsqueeze|pytorch-to-tensorflow|mirrorfuzz|一致|核查参数、结构、边界条件及原生计算绑定|
|review-e4caa07d1c4636121a16c3df|tf.linalg.lstsq|tensorflow-to-pytorch|dllens|有差异|核查 fast、正则化、求解方法和输入条件|
|review-84ed2c5f2faf4643d41d784b|tf.math.approx_max_k|tensorflow-to-pytorch|dllens|有差异|多输出与近似选择，需核查值、索引及并列项规则|
|review-34c41a352677af9dbde88f7a|tf.linalg.lstsq|tensorflow-to-pytorch|mirrorfuzz|有差异|核查 fast、正则化、求解方法和输入条件|
|review-6d6f30a9f449a0cbbd7d736a|torch.empty_strided|pytorch-to-tensorflow|dllens|有差异|未初始化值不构成数值预期，应核查布局与 stride|
|review-4818490ba99f887224519985|tf.linalg.lstsq|tensorflow-to-pytorch|dllens|有差异|核查 fast、正则化、求解方法和输入条件|
