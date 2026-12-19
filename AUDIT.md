# Release audit

30 package versions, 30 basic passes. Each decision covers only the named consumer behavior. No release was published.

|Method|Pass|Block|Review|
|---|---:|---:|---:|
|Basic check only|30|0|0|
|Token overlap + method gate|13|7|10|
|Meko + method gate|18|12|0|
|Direct check by package|18|12|0|

The direct check knows the package-to-test mapping. In this small set it matches the full workflow. The extra value measured below is method retrieval across different wording. These are authored tests, with no blind holdout.

## Method selection

- MEKO selected the intended method on 20/24 related prompts and returned a method on 6/6 unrelated prompts.
- BM25 selected the intended method on 13/24 related prompts and returned a method on 6/6 unrelated prompts.

The token overlap policy above and the BM25 wording test are different comparisons. The release runs use three fixed questions repeated across versions. A second input checks each decision after it has been recorded.

## Decisions

### click 8.1.8 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `152fa695e92a26e29a54911ae454a7c0`, `7692a477aa1db856523ac24ef7fbe9c8`, `e26a9e882fd0e33e5c161ae7e2f1eecd`.

### click 8.2.0 / BLOCK

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": false, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": false, "help": false, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": false, "exit": 0}`.

Meko message receipts: `c0216fdcaa19583579ef8ffd680d970f`, `ca7b1044de7b982b8c999e9fd407285a`, `f751c82e4148c1a7c80c23ea1f0d9c64`.

### click 8.2.1 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `2698d2f8ef754250622454ff0dfd6381`, `addb14a5c53ecf95b5272f024b7b8895`, `ca42bc83d2bbf42766bce5504d1f3f97`.

### click 8.3.0 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `ed7793995a7e54f25bf5b7d42c759df4`, `43bcd8d178c27198289fc7b6195f76e7`, `f6e9ce8c562e55ee312481fa46e9431a`.

### packaging 21.2 / PASS

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`.

Meko message receipts: `5a3759b5cdbd4562077ed7770b154fbd`, `68708468be136c9c5a93f9770b94e791`, `84cd881d3d777fb9f4016813e0eb80a1`.

### packaging 21.3 / PASS

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`.

Meko message receipts: `66f55847b8b8d34e1a6c3d8fccbea525`, `a3a056860e89bc72d54644c9436c03c3`, `958313e1e1943fd3a211fd6d410d6662`.

### packaging 22.0 / BLOCK

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`.

Meko message receipts: `ac40e59ba46980a88db3d46440300b82`, `82811de5a37f1775626f9e071c7ded57`, `39a092b780e434d225fc915802f38a60`.

### packaging 23.0 / BLOCK

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`.

Meko message receipts: `c69b8147a94a6d689fd447c0bc93c4ac`, `7c9ebd825d11fd247111df8d7678a079`, `b41801e403140590ccfe8dcf5487755c`.

### rich 13.7.1 / PASS

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": true, "expected": true, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": true, "expected": true, "passed": true, "exit": 0}`.

Meko message receipts: `e52ed73250611e0e39eac0edabf1a0e1`, `5ef18847e67d68358dd3a45b3d7dd9b2`, `cf0a8358616420cdd14922d8419d12db`.

### rich 13.8.0 / BLOCK

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": false, "expected": true, "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": false, "expected": true, "passed": false, "exit": 0}`.

Meko message receipts: `4f83e730995350d66731e3ffab3d32f6`, `5e6c7f97161068eface6b1951a3454e8`, `e7c95890bcdca707a8fc9ac5601f18b1`.

### rich 13.8.1 / BLOCK

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": false, "expected": true, "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": false, "expected": true, "passed": false, "exit": 0}`.

Meko message receipts: `f69d13db6d8a7c71881405fec416ea1c`, `4f0ee923dd478764b10bed8528a1c67b`, `d49c865dee1bd594dfa6126ac8f944a8`.

### rich 13.9.4 / BLOCK

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": false, "expected": true, "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": false, "expected": true, "passed": false, "exit": 0}`.

Meko message receipts: `117cdbf7fa860e2c5382d9222b094a07`, `7afa71c8619c11d40caff5e086a7fb6d`, `95380732531fd233d8e7c796f525647f`.

### click 8.0.4 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `9e18f2b13cdafc20f04219f3650cc4a1`, `b24aa80b04956a64c25280ea8e958991`, `143a2d6eacf635b6cea9a25c206245ca`.

### click 8.1.3 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `d19f8812bac193b0386f6d8160331f40`, `d24656762d3bacc8bee2705a8909841f`, `33a5abf31fd45e65a1c4734db180af4f`.

### click 8.1.6 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `91cd8e6aa96e929b54a0e2bcfab3a9e1`, `90df97690b26e171438627a269615511`, `6268b5d4a47e8b593e0663f490aae581`.

### click 8.1.7 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `bf47796d9d7dbf4939e7ece2058d7325`, `67c3fa4108a38767d216fe02222238c6`, `969d6d7fe1adb776b7c3028223f90895`.

### click 8.2.2 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `8226dd2b1e583dc2f8a3ebc120a3f0da`, `fe35632f4d48835e85fc5fd8bd4ad5cf`, `ae0b57bbe28485fcb7657529fa8ff543`.

### click 8.3.1 / PASS

Does passing a command line flag actually change the boolean received by the handler?

The basic check observed `{"help": false, "name": "Robert", "version": false}`. CLI boolean options: inspect the parsed callback argument with an explicit switch, not just a successful process.

Follow-up: `{"test": "switch", "observed": {"help": true, "name": "Robert", "version": false}, "expected": {"help": true, "version": false, "name": "Robert"}, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": {"version": true, "help": true, "name": "John Doe"}, "expected": {"help": true, "version": true, "name": "John Doe"}, "passed": true, "exit": 0}`.

Meko message receipts: `f040c395073cb6deaf58fdcf580bfa86`, `edad93a611374a4aaf404b3f07b56759`, `b3f9cce9ecb3e77f8b130fe3280e4b16`.

### packaging 20.9 / PASS

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`.

Meko message receipts: `f3628e5e4b4d894eef43e4ef634d5b30`, `e15485ed2d108a8be004fc004580cf8b`, `a9ab9ea2c29227061e15c5a7cf6595c8`.

### packaging 21.0 / PASS

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`.

Meko message receipts: `98890f13ab291486fae763804a3124ff`, `10d6a08a37b7f61e3a9ab230de596949`, `1705fdbb40b06329a736321b135cffe7`.

### packaging 21.1 / PASS

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": "pytz", "expected": "pytz", "passed": true, "exit": 0}`.

Meko message receipts: `b9299d8d213c0909a3e8bcddef6d49f3`, `4ef9f0ec110aed068f0a11a2e2acd208`, `114011c85c43d2b1cd030f01878207fa`.

### packaging 23.1 / BLOCK

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`.

Meko message receipts: `f29bb62dc5c467249ec2a93ba58f42e8`, `ee11267836085f59a8793c97a6e07b74`, `89762d66ae6f4ce73a5c6fe1ed6bedf7`.

### packaging 24.0 / BLOCK

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`.

Meko message receipts: `55e5d9337eac213d4672a7dbdb0ec6f2`, `40cd78382d7bcaf3f884dfe8f3651a8a`, `abc8386eb6dddc25e2fc6fb147269531`.

### packaging 25.0 / BLOCK

Can the requirement parser still read historical timezone dependencies with alphabetic suffixes?

The basic check observed `"pytz"`. Dependency reader: preserve support for old year and letter release identifiers in version constraints.

Follow-up: `{"test": "legacy", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": "InvalidRequirement", "expected": "pytz", "passed": false, "exit": 0}`.

Meko message receipts: `d3053a372af867ffcd87ef72553773af`, `2ac0770210a57329242047c371335bd8`, `00f2168c48ff93008db9622292ddae3d`.

### rich 13.5.3 / PASS

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": true, "expected": true, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": true, "expected": true, "passed": true, "exit": 0}`.

Meko message receipts: `ad7f5ff9490e0879967dacccd246c8b8`, `c387222c60f9f7e9c0eaeea84786ca4a`, `aa0bbbb50ff2459504d3beb2d447097c`.

### rich 13.6.0 / PASS

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": true, "expected": true, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": true, "expected": true, "passed": true, "exit": 0}`.

Meko message receipts: `afe94736d1d147bc680eeed0d1d1c3b4`, `5e438b21d2119bcdb8a8954884b80cfb`, `b3ec9444daeaf9e4e5738c65fce18d64`.

### rich 13.7.0 / PASS

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": true, "expected": true, "passed": true, "exit": 0}`. Second input: `{"test": "oracle", "observed": true, "expected": true, "passed": true, "exit": 0}`.

Meko message receipts: `c6f4357c6786ba0b48b5cf56e9a22238`, `28a6cd84fd3a2ae653feb13bc28cc8c8`, `7b8884b9d99e36cfbcf0c0682e22eb0e`.

### rich 13.9.1 / BLOCK

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": false, "expected": true, "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": false, "expected": true, "passed": false, "exit": 0}`.

Meko message receipts: `29ade414dcc734d3d2492fc2b7276fe5`, `1af9cd5185ed9a179ca1160f97d29e33`, `89c164dd660362a33ac1de2531e2c0d4`.

### rich 14.0.0 / BLOCK

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": false, "expected": true, "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": false, "expected": true, "passed": false, "exit": 0}`.

Meko message receipts: `3b6ebcec8d0e95a20096f7e9d85cfd6a`, `6984ac874760aa1e6de876abb2ef92de`, `e8d2017cea1a7e7764c2131673997d0d`.

### rich 14.1.0 / BLOCK

Will text redirected during console capture survive in an exported recording?

The basic check observed `true`. Terminal recorder: capture printed text in a buffer and inspect the exported transcript after leaving the capture block.

Follow-up: `{"test": "capture", "observed": false, "expected": true, "passed": false, "exit": 0}`. Second input: `{"test": "oracle", "observed": false, "expected": true, "passed": false, "exit": 0}`.

Meko message receipts: `9cfd3cf8c0bb9a71015f904b84609909`, `2c18f65a5b59fec613a96fd76fa5ca8f`, `78da8550890cfbb22efe8629ab831465`.
