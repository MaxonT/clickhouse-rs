from pathlib import Path
import sys

readme = Path('README.md').read_text()
section = readme.split('* `Variant` data type is supported', 1)[1]
snippet = section.split('```rust,no_run', 1)[1].split('```', 1)[0]
if sys.argv[1] == 'baseline':
    assert 'Array(Vec<u16>)' in snippet
    snippet = snippet.replace('Array(Vec<u16>)', 'Array(Vec<i16>)', 1)
program = '''
use clickhouse::{Client, error::Result};
#[tokio::main]
async fn main() -> Result<()> {
    let client = Client::default().with_url("http://localhost:8123");
    client.query("CREATE OR REPLACE TABLE readme_variant_test (id UInt64, var Variant(Array(UInt16), Bool, Date, String, UInt32)) ENGINE = MergeTree ORDER BY id").execute().await?;
    let mut insert = client.insert::<MyRow>("readme_variant_test").await?;
    insert.write(&MyRow { id: 1, var: MyRowVariant::Array(vec![3, 4]) }).await?;
    insert.end().await?;
    let rows = client.query("SELECT ?fields FROM readme_variant_test").fetch_all::<MyRow>().await?;
    assert_eq!(rows.len(), 1);
    assert_eq!(rows[0].id, 1);
    assert!(matches!(&rows[0].var, MyRowVariant::Array(values) if values == &[3, 4]));
    Ok(())
}
'''
Path('examples/readme_variant_regression.rs').write_text(snippet + program)
