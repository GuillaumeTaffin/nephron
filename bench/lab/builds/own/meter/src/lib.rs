/// The mean of what was read, or none when nothing was.
pub fn mean(values: &[f64]) -> Option<f64> {
    if values.is_empty() {
        return None;
    }
    Some(values.iter().sum::<f64>() / values.len() as f64)
}

pub fn parse(line: &str) -> Result<f64, std::num::ParseFloatError> {
    line.trim().parse()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn mean_of_nothing() {
        assert_eq!(mean(&[]), None);
    }

    #[test]
    fn mean_of_three() {
        assert_eq!(mean(&[1.0, 2.0, 6.0]), Some(3.0));
    }

    #[test]
    fn parses_a_line() {
        assert_eq!(parse(" 4.5 \n"), Ok(4.5));
    }
}
